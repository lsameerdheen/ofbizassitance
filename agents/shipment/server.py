# server.py - FastAPI surface for the OFBiz Shipment domain agent.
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

load_dotenv()

# initialize once at import (mirrors other domains)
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


app = FastAPI(title="OFBiz Shipment Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
def healthz():
    return {"ok": True, "domain": "shipment"}


def _reply_from(wf_response: dict) -> dict:
    result = wf_response.get("response") or {}
    if isinstance(result, dict):
        text = result.get("user_message") or result.get("reply") or result.get("message") or result.get("text")
        if text:
            return {"reply": text, "result": result}
    # sometimes response is the agent reply dict directly
    if isinstance(wf_response.get("reply"), dict):
        r = wf_response["reply"]
        text = r.get("text") or r.get("reply")
        if text:
            return {"reply": text, "result": r}
    return {"reply": result, "result": result}


@app.post("/auth")
async def auth(headers: Annotated[CommonHeaders, Header()]):
    wf_input: OfbizState = {
        "question": "",
        "knowledge": "",
        "reply": None,
        "ofbiztoken": headers.Authorization,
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
        "knowledge": "OFBiz Shipment domain documentation (outbound, picking, packing, carrier, delivery, receipt, closure).",
        "reply": None,
        "ofbiztoken": headers.ofbiztoken,
        "refreshtoken": headers.refreshtoken,
        "response": None,
        "action_type": "ASSISTANT",
        "user_id": turn.user_id,
        "thread_id": turn.session_id or f"user:{turn.user_id}:shipment",
    }
    wf_response = await wf_agents.ainvoke(wf_input)
    return _reply_from(wf_response)


@app.post("/refresh")
async def refresh(headers: Annotated[CommonHeaders, Header()], turn: Turn):
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")

    wf_input: OfbizState = {
        "question": turn.message,
        "knowledge": "OFBiz Shipment domain documentation (outbound, picking, packing, carrier, delivery, receipt, closure).",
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
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8092")), log_level="DEBUG")
