"""Deterministic offline stand-ins for OFBiz, System One and LiteLLM.

These endpoints exist so the Docker stack can be exercised end-to-end without
external OFBiz/LLM credentials. They are protocol-compatible with the calls the
agents and the MCP server already make; no application code needs mock flags.
"""
from __future__ import annotations

import base64
import json
import re
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="OFBiz offline mock services")

_ACCESS_PREFIX = "access-token-"
_REFRESH_PREFIX = "refresh-token-"


def _token(prefix: str) -> str:
    return f"{prefix}{uuid.uuid4().hex}"


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "ofbiz-offline-mocks"}


# --------------------------------------------------------------------------- #
# Mock OFBiz REST API (consumed by ofbiz-mcp/src/servers/ofbizserver.py)
# --------------------------------------------------------------------------- #
@app.get("/rest/api/openapi.json")
def openapi() -> dict[str, Any]:
    return {"openapi": "3.0.0", "info": {"title": "Mock OFBiz", "version": "1.0"}}


@app.post("/rest/auth/api/token")
async def get_token(request: Request) -> JSONResponse:
    header = request.headers.get("Authorization", "")
    raw = header.removeprefix("Basic ")
    try:
        decoded = base64.b64decode(raw).decode("utf-8")
    except Exception:
        decoded = ""
    if ":" not in decoded:
        return JSONResponse(
            status_code=401,
            content={"statusCode": 401, "statusDescription": "Unauthorized", "errorMessage": "Basic credentials required"},
        )
    username, password = decoded.split(":", 1)
    if username != "admin" or password != "ofbiz":
        return JSONResponse(
            status_code=401,
            content={"statusCode": 401, "statusDescription": "Unauthorized", "errorMessage": "Invalid credentials"},
        )
    return JSONResponse(
        content={
            "statusCode": 200,
            "statusDescription": "OK",
            "successMessage": "Authentication is successful.",
            "data": {
                "access_token": _token(_ACCESS_PREFIX),
                "refresh_token": _token(_REFRESH_PREFIX),
                "username": username,
            },
        }
    )


@app.post("/rest/auth/validate-token")
async def validate_token(request: Request) -> JSONResponse:
    token = request.headers.get("Validate-Token", "")
    if not token or token.startswith("expired-") or token.startswith("invalid-"):
        return JSONResponse(
            status_code=401,
            content={"statusCode": 401, "statusDescription": "Unauthorized", "errorMessage": "Token expired or invalid"},
        )
    return JSONResponse(
        content={
            "statusCode": 200,
            "statusDescription": "OK",
            "data": {"user": "admin", "token": token},
        }
    )


@app.post("/rest/auth/refresh-token")
async def refresh_token(request: Request) -> JSONResponse:
    token = request.headers.get("Validate-Token", "")
    if not token:
        return JSONResponse(status_code=401, content=[{"error": "refresh token required"}, 401])
    # The agent expects a two-element JSON array whose second item is the HTTP
    # status. New tokens are nested in the first element.
    return JSONResponse(
        content=[
            {
                "statusCode": 200,
                "statusDescription": "OK",
                "data": {
                    "access_token": _token(_ACCESS_PREFIX),
                    "refresh_token": _token(_REFRESH_PREFIX),
                },
            },
            200,
        ]
    )


# --------------------------------------------------------------------------- #
# Mock System One / Jev decision endpoint
# --------------------------------------------------------------------------- #
def _request_text(state: str) -> str:
    return state.rsplit("REQUEST:\n", 1)[-1].strip().lower()


def _pick_choice(name: str, question: dict[str, Any], text: str) -> str:
    criteria = question.get("criteria") or {}
    keys = list(criteria) or ["unknown"]
    if name == "action_verb":
        for verb in ("create", "apply", "settle", "void", "post", "close", "archive", "update", "read", "check", "inspect", "status"):
            if verb in text and verb in keys:
                return verb
        if "check" in text or "status" in text:
            return "read" if "read" in keys else keys[0]
    for key in keys:
        if key.lower() in text:
            return key
        value = str(criteria.get(key, "")).lower()
        if any(word in value for word in text.split() if len(word) > 4):
            return key
    return keys[0]


@app.post("/v1/systemone")
async def systemone(payload: dict[str, Any]) -> JSONResponse:
    questions: dict[str, Any] = payload.get("questions") or {}
    state = str(payload.get("state") or "")
    text = _request_text(state)
    answers: dict[str, Any] = {}
    for name, question in questions.items():
        qtype = question.get("type") if isinstance(question, dict) else None
        if qtype == "choice":
            answers[name] = {"choice": _pick_choice(name, question, text), "confidence": 0.95}
        elif qtype == "noul":
            value = 0.95 if name.startswith("has_") else 0.05
            answers[name] = {"noul": value}
        elif qtype == "score":
            answers[name] = {"score": 0.10}
        else:
            answers[name] = {"value": ""}
    return JSONResponse(content={"answers": answers})


# --------------------------------------------------------------------------- #
# Mock OpenAI/LiteLLM-compatible endpoint
# --------------------------------------------------------------------------- #
def _last_user_content(messages: list[dict[str, Any]]) -> str:
    for message in reversed(messages or []):
        if message.get("role") == "user":
            content = message.get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return " ".join(str(part.get("text", "")) for part in content if isinstance(part, dict))
    return ""


@app.post("/v1/chat/completions")
async def chat_completions(payload: dict[str, Any]) -> JSONResponse:
    content = _last_user_content(list(payload.get("messages") or []))
    goal = content
    try:
        parsed = json.loads(content)
        if isinstance(parsed, dict):
            goal = str(parsed.get("goal") or content)
    except (TypeError, json.JSONDecodeError):
        pass
    goal = re.sub(r"\s+", " ", goal)[:240]
    reply = {
        "intent": "read",
        "status": "success",
        "user_message": f"Mock domain operation completed for: {goal}",
        "goal": goal,
        "source": "offline-mock-llm",
    }
    return JSONResponse(
        content={
            "id": f"chatcmpl-{uuid.uuid4().hex}",
            "object": "chat.completion",
            "created": 0,
            "model": str(payload.get("model") or "mock-model"),
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": json.dumps(reply)},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
        }
    )


@app.post("/v1/embeddings")
async def embeddings(payload: dict[str, Any]) -> JSONResponse:
    inputs = payload.get("input") or []
    if isinstance(inputs, str):
        inputs = [inputs]
    data = [
        {
            "object": "embedding",
            "index": index,
            "embedding": [0.0] * 1536,
        }
        for index, _ in enumerate(inputs)
    ]
    return JSONResponse(
        content={
            "object": "list",
            "data": data,
            "model": str(payload.get("model") or "text-embedding-3-small"),
            "usage": {"prompt_tokens": 0, "total_tokens": 0},
        }
    )
