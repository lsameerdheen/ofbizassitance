"""Calls OFBiz's executeAnyOfbizService dispatcher over REST."""

from __future__ import annotations

import asyncio
import os
import ssl
from typing import Any, Mapping

import httpx

from .app import ToolError

DISPATCHER = "executeAnyOfbizService"


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, "").strip() or default


class OFBizClient:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.base_url = _env("OFBIZ_BASE_URL", "https://localhost:8443").rstrip("/")
        self.token_path = _env("OFBIZ_TOKEN_PATH", "/rest/auth/token")
        self.execute_path = _env("OFBIZ_EXECUTE_PATH", f"/rest/services/{DISPATCHER}")
        self.username = _env("OFBIZ_USERNAME")
        self.password = os.environ.get("OFBIZ_PASSWORD", "")
        self.static_token = _env("OFBIZ_TOKEN")
        self.timeout = float(_env("OFBIZ_TIMEOUT", "60"))
        self._transport = transport
        self._http: httpx.AsyncClient | None = None
        self._token: str | None = self.static_token or None
        self._token_lock = asyncio.Lock()

    def _verify(self) -> ssl.SSLContext | bool:
        if _env("OFBIZ_VERIFY_SSL", "true").lower() in ("false", "0", "no"):
            return False  # local development only
        ca_bundle = _env("OFBIZ_CA_BUNDLE")
        return ssl.create_default_context(cafile=ca_bundle) if ca_bundle else True

    @property
    def http(self) -> httpx.AsyncClient:
        if self._http is None:
            self._http = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                verify=self._verify(),
                transport=self._transport,
            )
        return self._http

    async def _get_token(self, stale: str | None = None) -> str:
        async with self._token_lock:
            # Another call may already have replaced the stale token.
            if self._token and self._token != stale:
                return self._token
            if not (self.username and self.password):
                raise ToolError(
                    "OFBiz token rejected or missing. Set OFBIZ_USERNAME and "
                    "OFBIZ_PASSWORD, or a valid OFBIZ_TOKEN."
                )
            try:
                response = await self.http.post(
                    self.token_path, auth=(self.username, self.password)
                )
            except httpx.HTTPError as exc:
                raise ToolError(f"Cannot reach OFBiz at {self.base_url}: {exc!r}") from exc
            body = _json_body(response)
            token = (body.get("data") or {}).get("access_token")
            if response.status_code != 200 or not token:
                raise ToolError(
                    f"OFBiz login failed (HTTP {response.status_code}): "
                    f"{body.get('errorMessage') or 'no access_token in response'}"
                )
            self._token = token
            return token

    async def execute(self, service_name: str, payload: Mapping[str, Any]) -> Any:
        """Run `service_name` through the dispatcher and return its result map."""
        request = {"serviceName": service_name, "payload": dict(payload)}
        token = self._token or await self._get_token()
        response = await self._post(service_name, request, token)
        if response.status_code == 401:
            # Rejected before execution, so one retry with a new token is safe.
            token = await self._get_token(stale=token)
            response = await self._post(service_name, request, token)

        body = _json_body(response)
        if not 200 <= response.status_code < 300:
            raise ToolError(
                f"{service_name} failed (HTTP {response.status_code}): {_error_text(body)}"
            )
        data = body.get("data", body)
        result = data.get("result", data) if isinstance(data, dict) else data
        # The dispatcher can succeed while the service it invoked returns an error.
        if isinstance(result, dict) and result.get("responseMessage") in ("error", "fail"):
            raise ToolError(f"{service_name} failed: {_error_text(result)}")
        return result

    async def _post(self, service_name: str, request: dict, token: str) -> httpx.Response:
        try:
            return await self.http.post(
                self.execute_path,
                json=request,
                headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            )
        except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
            raise ToolError(f"Cannot reach OFBiz at {self.base_url}: {exc!r}") from exc
        except httpx.HTTPError as exc:
            # Never retried: the service may already have changed data.
            raise ToolError(
                f"{service_name}: no response from OFBiz ({type(exc).__name__}). The "
                "outcome is unknown; check the data before calling it again."
            ) from exc


def _json_body(response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict):
        return body
    if response.status_code == 200:
        raise ToolError(
            f"OFBiz returned a non-JSON-object response from {response.request.url}. "
            "Check OFBIZ_BASE_URL and the OFBIZ_*_PATH settings."
        )
    return {"errorMessage": response.text[:500]}


def _error_text(body: Mapping[str, Any]) -> str:
    messages = [body.get("errorMessage"), body.get("errorDescription")]
    for key in ("errorMessageList", "additionalErrors"):
        extra = body.get(key)
        if isinstance(extra, list):
            messages.extend(extra)
    if body.get("errorMessageMap"):
        messages.append(body["errorMessageMap"])
    return "; ".join(str(m) for m in messages if m) or "no error message returned"


client = OFBizClient()


async def execute_service(
    service_name: str,
    arguments: Mapping[str, Any],
    renames: Mapping[str, str] | None = None,
) -> Any:
    """Entry point used by the generated tools. `None` arguments are left out."""
    renames = renames or {}
    payload = {renames.get(k, k): v for k, v in arguments.items() if v is not None}
    return await client.execute(service_name, payload)
