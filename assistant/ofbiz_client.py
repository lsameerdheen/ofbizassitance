"""OFBiz REST auth/service client used by assistant.
Reuses existing OFBiz auth endpoints (/rest/auth/token) and dispatcher endpoints.
"""
from __future__ import annotations

import base64
from typing import Any, Mapping

import httpx

from .config import CONFIG


class OFBizAuthError(Exception):
    pass


class OFBizClient:
    def __init__(self) -> None:
        self.base_url = CONFIG.ofbiz_base_url
        self.token_path = CONFIG.ofbiz_token_path
        self.execute_path = CONFIG.ofbiz_execute_path
        self.timeout = CONFIG.ofbiz_timeout
        self.verify = CONFIG.ofbiz_verify_ssl
        self._token: str | None = CONFIG.ofbiz_token or None

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout, verify=self.verify)

    @staticmethod
    def _basic_header(username: str, password: str) -> str:
        raw = f"{username}:{password}".encode("utf-8")
        return "Basic " + base64.b64encode(raw).decode("ascii")

    async def generate_token(self, authorization: str | None = None, username: str | None = None, password: str | None = None) -> dict[str, Any]:
        """GenerateToken: call OFBiz /auth/token. Accepts Basic auth header or username/password."""
        headers = {"Accept": "application/json"}
        auth = None
        if authorization:
            if authorization.lower().startswith("basic "):
                # OFBiz token endpoint accepts basic auth; forward as Authorization
                headers["Authorization"] = authorization
                auth = None
            else:
                headers["Authorization"] = authorization
        elif username is not None and password is not None:
            auth = (username, password)
        else:
            raise OFBizAuthError("Missing credentials")

        async with self._client() as c:
            resp = await c.post(self.token_path, headers=headers, auth=auth)
        body = _json(resp)
        if resp.status_code != 200:
            raise OFBizAuthError(body.get("errorMessage") or body.get("errors") or f"Auth failed ({resp.status_code})")
        data = body.get("data") or body
        access = data.get("access_token") or data.get("accessToken") or data.get("token")
        refresh = data.get("refresh_token") or data.get("refreshToken") or ""
        if not access:
            raise OFBizAuthError("No access_token in auth response")
        self._token = access
        return {
            "statusCode": 200,
            "statusDescription": "OK",
            "successMessage": "Authenticated",
            "accesstoken": access,
            "refreshtoken": refresh,
            "access_token": access,
            "refresh_token": refresh,
            "authendicated": "True",
            "raw": body,
        }

    async def validate_token(self, token: str) -> dict[str, Any]:
        """ValidateToken: validate by making a lightweight authorized call / checking token presence.
        OFBiz may not expose a dedicated validate endpoint; we use service dispatcher health-style call
        where possible, else treat a well-formed token as valid after a probe.
        """
        if not token:
            raise OFBizAuthError("Missing token")
        # Probe: call a harmless service via dispatcher. ping is common; fallback to userLogin check via performFind.
        probe_payload = {"serviceName": "ping", "payload": {}}
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json", "Content-Type": "application/json"}
        async with self._client() as c:
            resp = await c.post(self.execute_path, json=probe_payload, headers=headers)
        if resp.status_code == 401:
            return {"statusCode": 401, "valid": False, "reason": "Unauthorized"}
        # Some OFBiz installs may not have ping exposed; 200/403/500 with body still indicates token was accepted/rejected.
        if resp.status_code == 200:
            return {"statusCode": 200, "valid": True, "reason": "Token valid"}
        # If service not found but auth passed, OFBiz may return 200 with error body or 400.
        body = _json(resp)
        # If unauthorized-like message
        msg = str(body.get("errorMessage") or body.get("errors") or "").lower()
        if "unauthorized" in msg or "token" in msg and "invalid" in msg:
            return {"statusCode": 401, "valid": False, "reason": "Unauthorized"}
        # assume token accepted if not 401
        return {"statusCode": 200, "valid": True, "reason": f"Token accepted (probe status {resp.status_code})", "probe": body}

    async def refresh_token(self, refresh_token: str) -> dict[str, Any]:
        """RefreshToken: attempt refresh using OFBiz token endpoint conventions.
        If OFBiz deployment doesn't support refresh grant, raise a clear error.
        """
        if not refresh_token:
            raise OFBizAuthError("Missing refresh token")
        # Try common refresh patterns. We do not invent endpoints; reuse token endpoint.
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        attempts = [
            ({"grant_type": "refresh_token", "refresh_token": refresh_token}, None),
            ({"refresh_token": refresh_token}, None),
        ]
        last_body: dict[str, Any] = {}
        last_status = 0
        async with self._client() as c:
            for payload, auth in attempts:
                resp = await c.post(self.token_path, json=payload, headers=headers, auth=auth)
                last_status = resp.status_code
                last_body = _json(resp)
                if resp.status_code == 200:
                    data = last_body.get("data") or last_body
                    access = data.get("access_token") or data.get("accessToken")
                    refresh = data.get("refresh_token") or data.get("refreshToken") or refresh_token
                    if access:
                        self._token = access
                        return {
                            "statusCode": 200,
                            "statusDescription": "OK",
                            "accesstoken": access,
                            "refreshtoken": refresh,
                            "access_token": access,
                            "refresh_token": refresh,
                            "authendicated": "True",
                            "raw": last_body,
                        }
        raise OFBizAuthError(last_body.get("errorMessage") or f"Refresh failed ({last_status})")

    async def execute_service(self, service_name: str, payload: Mapping[str, Any], token: str | None = None) -> dict[str, Any]:
        tok = token or self._token
        if not tok:
            raise OFBizAuthError("Missing OFBiz token for service call")
        body = {"serviceName": service_name, "payload": dict(payload)}
        headers = {"Authorization": f"Bearer {tok}", "Accept": "application/json", "Content-Type": "application/json"}
        async with self._client() as c:
            resp = await c.post(self.execute_path, json=body, headers=headers)
        data = _json(resp)
        if resp.status_code >= 400:
            raise RuntimeError(f"{service_name} failed ({resp.status_code}): {data}")
        return data


def _json(resp: httpx.Response) -> dict[str, Any]:
    try:
        data = resp.json()
        return data if isinstance(data, dict) else {"data": data}
    except Exception:
        return {"raw": resp.text[:1000], "status": resp.status_code}
