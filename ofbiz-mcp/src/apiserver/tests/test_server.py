"""End-to-end check: FastMCP client -> HTTP stream -> server.py -> HTTP -> mock OFBiz.

Legacy manual script, kept for reference. It predates the current server layout
(one FastMCP app mounted per domain at /mcp/<domain>, relative imports in
server.py) and calls a module-level ``server.mcp`` that no longer exists, so it
does not run as-is. It is not part of any suite: the maintained offline suite is
``skills/testing/ofbiz-mcp``. It requires ``fastmcp`` installed in addition to
the server's own dependencies.
"""

import asyncio
import contextlib
import json
import os
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import httpx  # noqa: E402
from fastmcp import Client  # noqa: E402

import generate_tools as gen  # noqa: E402

SEEN: list[dict] = []
STATE = {"logins": 0, "expire_next": False}


class MockOFBiz(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        auth = self.headers.get("Authorization", "")
        if self.path == "/rest/auth/token":
            assert auth.startswith("Basic ")
            STATE["logins"] += 1
            return self.reply(200, {"data": {"access_token": f"t{STATE['logins']}"}})
        assert self.path == "/rest/services/executeAnyOfbizService", self.path
        if STATE["expire_next"] or auth != f"Bearer t{STATE['logins']}":
            STATE["expire_next"] = False
            return self.reply(401, {"errorMessage": "expired"})
        request = json.loads(raw)
        SEEN.append(request)
        payload = request["payload"]
        if payload.get("partyId") == "HTTP_ERROR":
            return self.reply(422, {"errorMessage": "permission denied"})
        if payload.get("partyId") == "SERVICE_ERROR":
            return self.reply(200, {"data": {"result": {
                "responseMessage": "error", "errorMessage": "party not found"}}})
        if payload.get("partyId") == "EXPIRE":
            payload["partyId"] = "OK"
        return self.reply(200, {"data": {"result": {"responseMessage": "success", "echo": request}}})


def text(result):
    return result.content[0].text


def schema_of(tool):
    return getattr(tool, "input_schema", None) or tool.inputSchema


async def call(client, name, args):
    return await client.call_tool(name, args, raise_on_error=False)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.asynccontextmanager
async def http_server(env):
    """Start `python server.py` and yield its MCP endpoint URL."""
    port = free_port()
    proc = await asyncio.create_subprocess_exec(
        sys.executable, str(ROOT / "server.py"), cwd=ROOT, env=env | {"MCP_PORT": str(port)},
        stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
    try:
        for _ in range(300):
            assert proc.returncode is None, "server exited during startup"
            try:
                (await asyncio.open_connection("127.0.0.1", port))[1].close()
                break
            except OSError:
                await asyncio.sleep(0.1)
        else:
            raise AssertionError("server did not start listening")
        yield f"http://127.0.0.1:{port}/mcp"
    finally:
        if proc.returncode is None:
            proc.terminate()
        await proc.wait()


async def check_http_security(url):
    body = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {},
        "clientInfo": {"name": "t", "version": "1"}}}
    base = {"Accept": "application/json, text/event-stream"}
    async with httpx.AsyncClient(trust_env=False) as http:
        for extra, expected in (({}, 200), ({"Host": "evil.example"}, 421),
                                ({"Origin": "http://evil.example"}, 403)):
            response = await http.post(url, json=body, headers=base | extra)
            assert response.status_code == expected, (extra, response.status_code)
    print("HTTP: normal request accepted; foreign Host and Origin rejected")


async def check_other_modes(env):
    # A non-loopback bind without an allow list must refuse to start.
    proc = await asyncio.create_subprocess_exec(
        sys.executable, str(ROOT / "server.py"), cwd=ROOT, env=env | {"MCP_HOST": "0.0.0.0"},
        stderr=asyncio.subprocess.PIPE)
    _, err = await asyncio.wait_for(proc.communicate(), 60)
    assert proc.returncode != 0 and b"MCP_ALLOWED_HOSTS" in err
    print("0.0.0.0 without MCP_ALLOWED_HOSTS refuses to start")

    allowed = env | {"MCP_HOST": "0.0.0.0", "MCP_ALLOWED_HOSTS": "mcp.internal",
                     "OFBIZ_MCP_TOOLS": "createPerson"}
    async with http_server(allowed) as url, httpx.AsyncClient(trust_env=False) as http:
        for host, rejected in (("mcp.internal:8000", False), ("evil.example", True)):
            response = await http.post(url, json={}, headers={"Host": host})
            assert (response.status_code == 421) == rejected, (host, response.status_code)
    print("MCP_ALLOWED_HOSTS is enforced")

    # OFBIZ_MCP_TOOLS: only the chosen tool is listed, and others cannot be called.
    only = env | {"OFBIZ_MCP_TOOLS": "createPerson"}
    async with http_server(only) as url, Client(url) as client:
        assert [t.name for t in await client.list_tools()] == ["createPerson"]
        before = len(SEEN)
        for hidden in ("createProduct", gen.DISPATCHER):
            try:
                refused = (await call(client, hidden, {})).is_error
            except Exception:
                refused = True
            assert refused, hidden
        assert len(SEEN) == before
    print("filtered-out tools are neither listed nor callable")


async def main():
    mock = ThreadingHTTPServer(("127.0.0.1", 0), MockOFBiz)
    threading.Thread(target=mock.serve_forever, daemon=True).start()
    env = dict(os.environ, OFBIZ_BASE_URL=f"http://127.0.0.1:{mock.server_port}",
               OFBIZ_USERNAME="admin", OFBIZ_PASSWORD="test-only")
    for key in [k for k in env if k.startswith(("MCP_", "OFBIZ_MCP_")) or k == "OFBIZ_TOKEN"]:
        del env[key]
    # Local test traffic must not go through any configured proxy.
    env["NO_PROXY"] = env["no_proxy"] = os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
    services = json.loads((ROOT / "serviceslist.json").read_text())["data"]["services"]

    started = time.time()
    async with http_server(env) as url, Client(url) as session:
        await check_http_security(url)
        tools = await session.list_tools()
        by_name = {t.name: t for t in tools}
        size = sum(len(t.model_dump_json(exclude_none=True, by_alias=True)) for t in tools)
        print(f"listed {len(tools)} tools in {time.time() - started:.1f}s; "
              f"tool definitions = {size / 1e6:.1f} MB")

        # 1. Every service has exactly one tool with exactly the expected parameters.
        assert len(tools) == len(services) == len(by_name)
        for service in services:
            tool = by_name[gen.tool_name(service["serviceName"])]
            if service["serviceName"] == gen.DISPATCHER:
                expected = {"serviceName", "payload"}
            else:
                expected = {p for p in service["inParams"]
                            if p not in gen.FRAMEWORK_PARAMS and not p.startswith("login.")}
            actual = set(schema_of(tool).get("properties", {}))
            # Sanitised names appear in the schema; compare after the same cleanup.
            clean = lambda names: {n.strip().replace("-", "_").replace(".", "_").lstrip("_") for n in names}
            assert clean(actual) == clean(expected), (tool.name, actual ^ expected)
        print("schemas match serviceslist.json for every service")

        # 2. Every tool, called once, reaches the dispatcher under the right service name.
        for service in services:
            name = service["serviceName"]
            args = {"serviceName": "ping", "payload": {}} if name == gen.DISPATCHER else {}
            result = await call(session, gen.tool_name(name), args)
            assert not result.is_error, (name, text(result))
            assert SEEN[-1] == {"serviceName": "ping" if name == gen.DISPATCHER else name, "payload": {}}, (name, SEEN[-1])
        print(f"called all {len(services)} tools: each sent the correct dispatcher request")

        # 3. Every parameter of every tool arrives under its original OFBiz name.
        for service in services:
            name = service["serviceName"]
            if name == gen.DISPATCHER:
                continue
            props = schema_of(by_name[gen.tool_name(name)]).get("properties", {})
            result = await call(session, gen.tool_name(name), {p: "v" for p in props})
            assert not result.is_error, (name, text(result))
            wanted = {p.strip() for p in service["inParams"]
                      if p not in gen.FRAMEWORK_PARAMS and not p.startswith("login.")}
            assert set(SEEN[-1]["payload"]) == wanted, (name, set(SEEN[-1]["payload"]) ^ wanted)
        print("every parameter arrives under its original OFBiz name")

        # 4. Value types, falsy values and errors.
        values = {"partyId": "P1", "firstName": "Asha", "height": 0, "comments": ""}
        await call(session, "createPerson", values)
        assert SEEN[-1]["payload"] == values, SEEN[-1]
        await call(session, gen.DISPATCHER, {"serviceName": "createPerson", "payload": {"a": {"b": [1, False]}}})
        assert SEEN[-1] == {"serviceName": "createPerson", "payload": {"a": {"b": [1, False]}}}
        for marker, message in (("HTTP_ERROR", "permission denied"), ("SERVICE_ERROR", "party not found")):
            result = await call(session, "createPerson", {"partyId": marker})
            assert result.is_error and message in text(result), text(result)
        before, logins = len(SEEN), STATE["logins"]
        STATE["expire_next"] = True
        result = await call(session, "createPerson", {"partyId": "EXPIRE"})
        assert not result.is_error and STATE["logins"] == logins + 1 and len(SEEN) == before + 1
        print("values, error reporting and token refresh behave correctly")
    await check_other_modes(env)
    mock.shutdown()

    # 5. Filters.
    code = ("import asyncio, server; "
            "print(len(asyncio.run(server.mcp.list_tools())), flush=True)")
    for extra, count in (({"OFBIZ_MCP_MODULES": "party"}, None),
                         ({"OFBIZ_MCP_TOOLS": "createPerson,createProduct"}, 2)):
        proc = await asyncio.create_subprocess_exec(
            sys.executable, "-c", code, cwd=ROOT, env=env | extra, stdout=asyncio.subprocess.PIPE)
        output = int((await proc.communicate())[0])
        assert proc.returncode == 0 and (count is None or output == count)
        print(f"filter {extra} -> {output} tools")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
