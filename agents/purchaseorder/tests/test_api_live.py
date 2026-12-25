"""Live Docker API contract for the purchase-order agent."""
from __future__ import annotations

import base64
import json
import os

import httpx
import pytest

DOMAIN = "purchaseorder"
PORT = "8090"
PROMPT = "Create a purchase order PO-1001 for vendor VEND-1001"
FRAGMENT = "PO-1001"
BASE_URL = os.environ.get("OFBIZ_PURCHASEORDER_BASE_URL", f"http://localhost:{PORT}")
BASIC_ADMIN_OFBIZ = "Basic " + base64.b64encode(b"admin:ofbiz").decode("ascii")


@pytest.mark.skipif(os.getenv("RUN_LIVE_API_TESTS") != "1", reason="set RUN_LIVE_API_TESTS=1 with the Docker stack running")
def test_live_auth_chat_and_refresh():
    with httpx.Client(base_url=BASE_URL, timeout=180) as client:
        health = client.get("/healthz")
        assert health.status_code == 200, health.text

        auth = client.post("/auth", headers={"Authorization": BASIC_ADMIN_OFBIZ})
        assert auth.status_code == 200, auth.text
        tokens = auth.json().get("response", auth.json())
        assert tokens.get("authendicated") == "True"
        access, refresh = tokens["accesstoken"], tokens["refreshtoken"]
        assert access and refresh

        chat = client.post(
            "/chat",
            headers={"ofbiztoken": access, "refreshtoken": refresh},
            json={"user_id": "admin", "message": PROMPT, "session_id": f"live-{DOMAIN}"},
        )
        assert chat.status_code == 200, chat.text
        assert FRAGMENT in json.dumps(chat.json())

        refreshed = client.post(
            "/refresh",
            headers={"ofbiztoken": "expired-access-token", "refreshtoken": refresh},
            json={"user_id": "admin", "message": "refresh expired access token"},
        )
        assert refreshed.status_code == 200, refreshed.text
        payload = refreshed.json()
        response = payload.get("response", payload)
        assert response.get("statusCode") == 200, response
        assert response.get("data", {}).get("access_token"), response
