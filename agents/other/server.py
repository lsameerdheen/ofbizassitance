# server.py - FastAPI surface for the OFBiz Other (misc / reference data) agent.
from __future__ import annotations

import asyncio
import os
from typing import Annotated

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agentworkflow import OfbizState, _startup
from agentworkflow import app as wf_agents

load_dotenv()  # Load environment variables from .env file

OTHER_KNOWLEDGE = (
    "OFBiz Other domain documentation (the 'everything else' bucket: units of "
    "measure and conversions, geo, enumeration and status types, custom time "
    "periods, temporal expressions, notes, documents and document attributes, "
    "deliverables, service / job configuration, entity-sync configuration and "
    "read-only cross-domain performFind lookups)."
)


# initialize once at import (mirrors agents/humanres/server.py)
async def init():
    print("agentworkflow._startup is called")
    return await _startup()


status = asyncio.run(init())


class CommonHeaders(BaseModel):
    host: str
    user_agent: str | None = None
    ofbiztoken: str | None = None
    Authorization: str | None = None
    refreshtoken: str | None = None


class Turn(BaseModel):
    user_id: str
    message: str
    session_id: str | None = None


app = FastAPI(title="OFBiz Other Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
def healthz():
    return {"ok": True, "domain": "other"}


def _reply_from(wf_response: dict) -> dict:
    """Normalise the workflow response into a UI-friendly reply payload."""
    result = wf_response.get("response") or {}
    if isinstance(result, dict):
        text = (
            result.get("user_message")
            or result.get("reply")
            or result.get("message")
        )
        if text:
            return {"reply": text, "result": result}
    return {"reply": result, "result": result}


@app.post("/auth")
async def auth(headers: Annotated[CommonHeaders, Header()]):
    wf_input: OfbizState = {
        "question": "",
        "knowledge": "",
        "reply": None,
        "ofbiztoken": headers.Authorization,  # Authorization header carries the basic token
        "response": None,
        "action_type": "AUTHENTICATE",
    }
    wf_response = await wf_agents.ainvoke(wf_input)
    if (wf_response.get("response") or {}).get("authendicated") == "False":
        raise HTTPException(status_code=401, detail="Invalid OFBiz token")
    return wf_response


@app.post("/chat")
async def chat(headers: Annotated[CommonHeaders, Header()], turn: Turn):
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")

    wf_input: OfbizState = {
        "question": turn.message,
        "knowledge": OTHER_KNOWLEDGE,
        "reply": None,
        "ofbiztoken": headers.ofbiztoken,   # access token
        "refreshtoken": headers.refreshtoken,
        "response": None,
        "action_type": "ASSISTANT",
        "user_id": turn.user_id,
    }
    wf_response = await wf_agents.ainvoke(wf_input)
    print("response - server.py", wf_response)
    return _reply_from(wf_response)


@app.post("/refresh")
async def refresh(headers: Annotated[CommonHeaders, Header()], turn: Turn):
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")

    wf_input: OfbizState = {
        "question": turn.message,
        "knowledge": OTHER_KNOWLEDGE,
        "reply": None,
        "ofbiztoken": headers.ofbiztoken,
        "refreshtoken": headers.refreshtoken,
        "response": None,
        "action_type": "REFRESHTOKEN",
        "user_id": turn.user_id,
    }
    wf_response = await wf_agents.ainvoke(wf_input)
    return wf_response


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8100")), log_level="DEBUG")
