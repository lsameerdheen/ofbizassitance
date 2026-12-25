# agentworkflow.py
"""LangGraph auth + chat workflow for the OFBiz Shipment agent.

Same shape as other domain agents:
  AUTHENTICATE / VALIDATE_TOKEN / REFRESHTOKEN / ASSISTANT
        |
        +-- chat -> shipment orchestrator pool (Redis checkpointer + Qdrant store)

Token validation uses MCP only (ofbizserver_ofbiz_api_validateToken) over MCP_SERVER_URL.
"""
from __future__ import annotations

import asyncio
import hashlib
import itertools
import json
import logging
import os
from dataclasses import dataclass
from typing import Any, Literal, Optional, TypedDict

from fastmcp import Client
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from agent import build_orchestrator as shipment_orchestrator, orchestrate_async
from agent_builder import MemoryHandles

logger = logging.getLogger(__name__)

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")
AGENT_POOL_SIZE = int(os.getenv("AGENT_POOL_SIZE", "1"))


def _mcp_client() -> Client:
    return Client(MCP_SERVER_URL)


def _unwrap(result: Any) -> Any:
    # FastMCP CallToolResult -> structured/text content
    if result is None:
        return None
    # newer fastmcp may expose .data
    data = getattr(result, "data", None)
    if data is not None:
        return data
    structured = getattr(result, "structured_content", None)
    if structured is not None:
        return structured
    content = getattr(result, "content", None)
    if content:
        texts = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                texts.append(text)
        if texts:
            raw = "\n".join(texts)
            try:
                return json.loads(raw)
            except Exception:
                return raw
    # dict-like
    if isinstance(result, dict):
        return result
    return result


async def ofbizserver_ofbiz_api_validateToken(ofbiztoken: str) -> Any:
    async with _mcp_client() as client:
        res = await client.call_tool(
            "ofbizserver_ofbiz_api_validateToken", {"ofbiztoken": ofbiztoken}
        )
    return _unwrap(res)


async def ofbizserver_ofbiz_api_getToken(auth: str) -> Any:
    async with _mcp_client() as client:
        res = await client.call_tool("ofbizserver_ofbiz_api_getToken", {"auth": auth})
    return _unwrap(res)


async def ofbizserver_ofbiz_api_refresh(refreshtoken: str) -> Any:
    async with _mcp_client() as client:
        res = await client.call_tool(
            "ofbizserver_ofbiz_api_refreshToken", {"ofbiztoken": refreshtoken}
        )
    return _unwrap(res)


class OfbizState(TypedDict, total=False):
    question: str
    knowledge: str
    ofbiztoken: str
    reply: Optional[object]
    response: Optional[object]
    action_type: str
    user_id: str
    thread_id: str
    refreshtoken: str


class _BoundAgent:
    def __init__(self, agent: Any, lock: asyncio.Lock):
        self.agent = agent
        self.lock = lock


_agents: list[_BoundAgent] = []
_agent_rr: itertools.cycle[_BoundAgent] | None = None
_memory: MemoryHandles | None = None
_pool_ready = False
_pool_loop: asyncio.AbstractEventLoop | None = None
_pool_lock = asyncio.Lock()


def _digest_for_memory(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:16]


async def _get_pool() -> list[_BoundAgent]:
    global _agents, _agent_rr, _memory, _pool_ready, _pool_loop
    loop = asyncio.get_running_loop()
    if _pool_ready and _pool_loop is loop:
        return _agents
    async with _pool_lock:
        if _pool_ready and _pool_loop is loop:
            return _agents
        if _pool_ready and _memory is not None:
            try:
                await _memory.__aexit__(None, None, None)
            except Exception as exc:
                logger.warning("Closing stale shipment memory handles failed: %s", exc)
        _memory = MemoryHandles()
        await _memory.__aenter__()
        _agents = []
        for _ in range(max(1, AGENT_POOL_SIZE)):
            agent = shipment_orchestrator(checkpointer=_memory.redis_cp, store=_memory.ltm_store)
            _agents.append(_BoundAgent(agent=agent, lock=asyncio.Lock()))
        _agent_rr = itertools.cycle(_agents)
        _pool_loop = loop
        _pool_ready = True
        logger.info("Shipment agent pool ready (%d workers)", len(_agents))
        return _agents


def _next_agent() -> _BoundAgent:
    if not _agent_rr:
        raise RuntimeError("agent pool not initialized")
    return next(_agent_rr)


async def _startup():
    # Agent pool and Redis/Qdrant handles must be created on the Uvicorn event
    # loop, not during the import-time asyncio.run() in server.py.
    return {"ok": True}


async def authenticate(state: OfbizState) -> Command[Literal["__end__"]]:
    basic_token = (state.get("ofbiztoken") or "").removeprefix("Basic ")
    try:
        result = await ofbizserver_ofbiz_api_getToken(basic_token)
    except Exception as exc:
        logger.exception("MCP auth failed: %s", exc)
        return Command(goto=END, update={"response": {"authendicated": "False", "error": str(exc)}})

    data = result.get("data") if isinstance(result, dict) else None
    data = data if isinstance(data, dict) else (result if isinstance(result, dict) else {})
    access = data.get("access_token") or data.get("token") or data.get("ofbizToken")
    refresh = data.get("refresh_token")
    if access:
        response = {"authendicated": "True", "raw": result}
        if access:
            response["accesstoken"] = access
        if refresh:
            response["refreshtoken"] = refresh
        return Command(goto=END, update={"response": response})
    return Command(goto=END, update={"response": {"authendicated": "False", "raw": result}})


async def validate_token(state: OfbizState) -> Command[Literal["__end__"]]:
    token = state.get("ofbiztoken") or ""
    try:
        result = await ofbizserver_ofbiz_api_validateToken(token)
    except Exception as exc:
        logger.exception("MCP validateToken failed: %s", exc)
        return Command(goto=END, update={"response": {"valid": False, "error": str(exc)}})

    valid = False
    if isinstance(result, dict):
        if str(result.get("statusCode")) == "200":
            valid = True
        if str(result.get("valid")).lower() == "true":
            valid = True
        if str(result.get("responseMessage")).lower() == "success":
            valid = True
        if result.get("userLoginId") or result.get("partyId"):
            valid = True
    if valid:
        return Command(goto=END, update={"response": {"valid": True, "raw": result}})
    return Command(goto=END, update={"response": {"valid": False, "raw": result}})


async def refresh_token(state: OfbizState) -> Command[Literal["__end__"]]:
    try:
        result = await ofbizserver_ofbiz_api_refresh(state.get("refreshtoken") or "")
    except Exception as exc:
        return Command(goto=END, update={"response": {"ok": False, "error": str(exc)}})
    return Command(goto=END, update={"response": result})


async def assistant(state: OfbizState) -> Command[Literal["__end__"]]:
    await _get_pool()
    worker = _next_agent()
    question = state.get("question") or ""
    user_id = state.get("user_id") or "anon"
    thread_id = state.get("thread_id") or f"user:{user_id}:shipment"
    async with worker.lock:
        reply = await orchestrate_async(
            question,
            thread_id=thread_id,
            memory_digest="",
            agent=worker.agent,
            context={},
        )
    return Command(goto=END, update={"reply": reply, "response": reply})


def router(state: OfbizState):
    action = (state.get("action_type") or "ASSISTANT").upper()
    if action == "AUTHENTICATE":
        return "authenticate"
    if action == "VALIDATE_TOKEN":
        return "validate_token"
    if action == "REFRESHTOKEN":
        return "refresh_token"
    return "assistant"


workflow = StateGraph(OfbizState)
workflow.add_node("authenticate", authenticate)
workflow.add_node("validate_token", validate_token)
workflow.add_node("refresh_token", refresh_token)
workflow.add_node("assistant", assistant)
workflow.add_conditional_edges(START, router)
workflow.add_edge("assistant", END)
workflow.add_edge("authenticate", END)
workflow.add_edge("validate_token", END)
workflow.add_edge("refresh_token", END)
app = workflow.compile()
