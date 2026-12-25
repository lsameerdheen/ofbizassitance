"""Live orders-domain business-operation tests over the MCP endpoint.

Every OFBiz call goes through the MCP server (default
``http://127.0.0.1:8000/mcp``, override with ``MCP_SERVER_URL``); the agent never
talks to the OFBiz REST API directly. These tests are skipped unless
``RUN_LIVE_MCP_TESTS=1`` and the MCP server is reachable.
"""
from __future__ import annotations

import base64
import json
import os

import httpx
import pytest

MCP_URL = os.environ.get("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp")
HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


class MCPClient:
    """Minimal stateless streamable-HTTP MCP client (one session per tool call)."""

    def __init__(self) -> None:
        self._client = httpx.Client(timeout=90.0)
        response = self._client.post(
            MCP_URL,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "orders-pytest", "version": "1.0"},
                },
            },
            headers=HEADERS,
        )
        self._session = response.headers.get("mcp-session-id")
        assert self._session, f"MCP initialize failed: {response.text[:300]}"
        self._client.post(
            MCP_URL,
            json={"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
            headers={**HEADERS, "Mcp-Session-Id": self._session},
        )

    def call(self, name: str, arguments: dict | None = None) -> dict:
        response = self._client.post(
            MCP_URL,
            json={
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments or {}},
            },
            headers={**HEADERS, "Mcp-Session-Id": self._session},
        )
        body = response.text
        for line in body.splitlines():
            if line.startswith("data:"):
                body = line[5:].strip()
                break
        payload = json.loads(body)
        result = payload["result"]
        assert result.get("isError") is not True, f"{name} failed: {result}"
        text = result["content"][0]["text"]
        try:
            return json.loads(text)
        except (ValueError, TypeError):
            return {"raw": text}

    def close(self) -> None:
        self._client.close()


@pytest.fixture(scope="module")
def mcp(live_mode):
    if not live_mode:
        pytest.skip("set RUN_LIVE_MCP_TESTS=1 to run live MCP business operations")
    try:
        client = MCPClient()
    except Exception as exc:  # pragma: no cover - integration guard
        pytest.skip(f"MCP server not reachable at {MCP_URL}: {exc}")
    yield client
    client.close()


def test_db_healthz(mcp):
    assert mcp.call("ofbizserver_ofbiz_db_healthz")["postgres_healthy"] == "true"


def test_token_tools_go_through_mcp(mcp):
    auth = base64.b64encode(b"admin:ofbiz").decode()
    granted = mcp.call("ofbizserver_ofbiz_api_getToken", {"auth": auth})
    token = granted["data"]["access_token"]
    assert token

    validated = mcp.call("ofbizserver_ofbiz_api_validateToken", {"ofbiztoken": token})
    assert validated["statusCode"] == 200


def test_find_orders(mcp):
    result = mcp.call("order_findOrders", {"viewSize": 2, "viewIndex": 0})
    assert result["responseMessage"] == "success"
    assert isinstance(result["orderList"], list)


def test_find_party(mcp):
    result = mcp.call("party_findParty", {"VIEW_SIZE": "2", "VIEW_INDEX": "0"})
    assert isinstance(result.get("partyTypes"), list)


def test_product_inventory(mcp):
    result = mcp.call("inventory_getProductInventoryAvailable", {"productId": "GZ-2644"})
    assert result
