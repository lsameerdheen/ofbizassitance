"""HTTP-contract tests for ``OFBizClient`` using ``httpx.MockTransport``.

No OFBiz server, no network: a handler records requests and returns scripted
responses. The tests cover token acquisition and retry, payload shaping, error
surfaces (dispatcher errors, non-2xx, non-JSON, transport failures) and the
``execute_service`` wrapper used by every generated tool.
"""
from __future__ import annotations

import json
import os
import unittest
from unittest.mock import patch

import httpx

import support

support.ensure_runtime()

import ofbiz_mcp.client as client_module  # noqa: E402
from ofbiz_mcp.client import OFBizClient, execute_service  # noqa: E402

BASE_ENV = {
    "OFBIZ_BASE_URL": "https://ofbiz.test",
    "OFBIZ_USERNAME": "",
    "OFBIZ_PASSWORD": "",
    "OFBIZ_TOKEN": "",
    "OFBIZ_TIMEOUT": "5",
}


class RecordingHandler:
    """Async ``httpx`` handler that scripts responses and records requests."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests = []

    async def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if not self.responses:
            raise AssertionError(f"unexpected request: {request.method} {request.url}")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    @property
    def paths(self):
        return [r.url.path for r in self.requests]


def make_client(handler, **env):
    merged = dict(BASE_ENV)
    merged.update(env)
    with patch.dict(os.environ, merged, clear=False):
        return OFBizClient(transport=httpx.MockTransport(handler))


def ok(payload, status=200):
    return httpx.Response(status, json=payload)


class ExecuteTests(unittest.IsolatedAsyncioTestCase):
    async def test_static_token_is_used_without_a_login_call(self):
        handler = RecordingHandler(ok({"data": {"result": {"orderId": "ORD-1"}}}))
        client = make_client(handler, OFBIZ_TOKEN="static-token")

        result = await client.execute("createOrder", {"productId": "P1"})

        self.assertEqual(result, {"orderId": "ORD-1"})
        self.assertEqual(len(handler.requests), 1)
        request = handler.requests[0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(request.url.path, "/rest/services/executeAnyOfbizService")
        self.assertEqual(request.headers["Authorization"], "Bearer static-token")
        self.assertEqual(
            json.loads(request.content),
            {"serviceName": "createOrder", "payload": {"productId": "P1"}},
        )

    async def test_missing_token_and_credentials_is_a_tool_error(self):
        client = make_client(RecordingHandler())
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        self.assertIn("OFBIZ_USERNAME", str(ctx.exception))

    async def test_username_password_logs_in_once_and_caches_the_token(self):
        handler = RecordingHandler(
            ok({"data": {"access_token": "fresh"}}),
            ok({"data": {"result": {"ok": True}}}),
            ok({"data": {"result": {"ok": True}}}),
        )
        client = make_client(
            handler, OFBIZ_USERNAME="admin", OFBIZ_PASSWORD="ofbiz"
        )

        await client.execute("a", {})
        await client.execute("b", {})

        self.assertEqual(handler.paths.count("/rest/auth/token"), 1)
        self.assertEqual(
            handler.requests[1].headers["Authorization"], "Bearer fresh"
        )
        self.assertEqual(
            handler.requests[2].headers["Authorization"], "Bearer fresh"
        )

    async def test_401_triggers_one_retry_with_a_new_token(self):
        handler = RecordingHandler(
            httpx.Response(401, json={"errorMessage": "expired"}),
            ok({"data": {"access_token": "fresh"}}),
            ok({"data": {"result": {"ok": True}}}),
        )
        client = make_client(
            handler,
            OFBIZ_USERNAME="admin",
            OFBIZ_PASSWORD="ofbiz",
            OFBIZ_TOKEN="stale",
        )

        result = await client.execute("createOrder", {"x": 1})

        self.assertEqual(result, {"ok": True})
        self.assertEqual(handler.paths, [
            "/rest/services/executeAnyOfbizService",
            "/rest/auth/token",
            "/rest/services/executeAnyOfbizService",
        ])
        self.assertEqual(handler.requests[0].headers["Authorization"], "Bearer stale")
        self.assertEqual(handler.requests[2].headers["Authorization"], "Bearer fresh")

    async def test_failed_login_raises_tool_error(self):
        handler = RecordingHandler(
            ok({"errorMessage": "bad credentials"}, status=403)
        )
        client = make_client(
            handler, OFBIZ_USERNAME="admin", OFBIZ_PASSWORD="wrong"
        )
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        self.assertIn("HTTP 403", str(ctx.exception))
        self.assertIn("bad credentials", str(ctx.exception))

    async def test_dispatcher_success_is_unwrapped(self):
        handler = RecordingHandler(ok({"data": {"result": {"value": 7}}}))
        client = make_client(handler, OFBIZ_TOKEN="t")
        self.assertEqual(await client.execute("svc", {}), {"value": 7})

    async def test_data_without_result_is_returned_as_is(self):
        handler = RecordingHandler(ok({"data": {"value": 7}}))
        client = make_client(handler, OFBIZ_TOKEN="t")
        self.assertEqual(await client.execute("svc", {}), {"value": 7})

    async def test_result_can_be_a_non_dict_value(self):
        handler = RecordingHandler(ok({"data": {"result": 42}}))
        client = make_client(handler, OFBIZ_TOKEN="t")
        self.assertEqual(await client.execute("svc", {}), 42)

    async def test_non_2xx_raises_with_error_text(self):
        handler = RecordingHandler(
            ok(
                {
                    "errorMessage": "createOrder failed",
                    "errorMessageList": ["product missing", "party missing"],
                },
                status=500,
            )
        )
        client = make_client(handler, OFBIZ_TOKEN="t")
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        message = str(ctx.exception)
        self.assertIn("HTTP 500", message)
        self.assertIn("createOrder failed", message)
        self.assertIn("product missing", message)
        self.assertIn("party missing", message)

    async def test_service_level_error_inside_a_200_raises(self):
        handler = RecordingHandler(
            ok({"data": {"result": {"responseMessage": "error", "errorMessage": "boom"}}})
        )
        client = make_client(handler, OFBIZ_TOKEN="t")
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        self.assertIn("createOrder failed", str(ctx.exception))
        self.assertIn("boom", str(ctx.exception))

    async def test_fail_response_message_also_raises(self):
        handler = RecordingHandler(
            ok({"data": {"result": {"responseMessage": "fail"}}})
        )
        client = make_client(handler, OFBIZ_TOKEN="t")
        with self.assertRaises(client_module.ToolError):
            await client.execute("createOrder", {})

    async def test_non_json_200_raises_with_a_configuration_hint(self):
        handler = RecordingHandler(
            httpx.Response(200, text="<html>login</html>")
        )
        client = make_client(handler, OFBIZ_TOKEN="t")
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        self.assertIn("non-JSON-object", str(ctx.exception))

    async def test_non_json_error_uses_the_body_text(self):
        handler = RecordingHandler(httpx.Response(502, text="upstream down"))
        client = make_client(handler, OFBIZ_TOKEN="t")
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        self.assertIn("upstream down", str(ctx.exception))

    async def test_connection_error_is_wrapped_and_not_retried(self):
        handler = RecordingHandler(httpx.ConnectError("refused"))
        client = make_client(handler, OFBIZ_TOKEN="t")
        with self.assertRaises(client_module.ToolError) as ctx:
            await client.execute("createOrder", {})
        self.assertIn("Cannot reach OFBiz", str(ctx.exception))
        # A transport failure may have changed data, so it is never retried.
        self.assertEqual(len(handler.requests), 1)


class ExecuteServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_none_arguments_are_dropped(self):
        calls = []

        class FakeClient:
            async def execute(self, service, payload):
                calls.append((service, payload))
                return "ok"

        with patch.object(client_module, "client", FakeClient()):
            result = await execute_service(
                "createOrder", {"a": 1, "b": None, "c": "", "d": 0}
            )

        self.assertEqual(result, "ok")
        self.assertEqual(calls, [("createOrder", {"a": 1, "c": "", "d": 0})])

    async def test_renames_are_applied_to_the_payload(self):
        calls = []

        class FakeClient:
            async def execute(self, service, payload):
                calls.append((service, payload))

        with patch.object(client_module, "client", FakeClient()):
            await execute_service(
                "svc", {"order_id": "O1", "p_class": "x"}, {"order_id": "order-id"}
            )

        self.assertEqual(calls, [("svc", {"order-id": "O1", "p_class": "x"})])

    async def test_no_renames_keeps_names(self):
        calls = []

        class FakeClient:
            async def execute(self, service, payload):
                calls.append(payload)

        with patch.object(client_module, "client", FakeClient()):
            await execute_service("svc", {"a": 1})

        self.assertEqual(calls, [{"a": 1}])


if __name__ == "__main__":
    unittest.main()
