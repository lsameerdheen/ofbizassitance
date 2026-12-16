from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any, TypedDict, Literal, Optional
import asyncio
import hashlib
import itertools
import json
import logging
import os

from langchain_litellm import ChatLiteLLM
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command
from deepagents import create_deep_agent
from fastmcp import Client
from agent import build_orchestrator as order_orchestrator, orchestrate_async
from agent_builder import MemoryHandles
from tools.ofbiz_tools import _startupmcp
from tools.ofbiz_tools import OFBIZ_MCP_CLIENT
from systemonedecition import verify as _verify_reply           # optional, for tracing



logger = logging.getLogger(__name__)

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8088/mcp")
AGENT_POOL_SIZE = int(os.getenv("AGENT_POOL_SIZE", "1"))
 
# Runs synchronousl during module import
#status = asyncio.run(init())


# ---------------------------------------------------------------------------
# LOAD-BALANCED WORKER POOL FOR AGENTS & PERSISTENCE STORES
# ---------------------------------------------------------------------------
@dataclass
class AgentWorker:
    """Represents a single initialized agent + persistence store partition."""
    worker_id: int
    agent: Any
    redis_cp: Any
    quatrant_store: Any
    in_flight: int = 0
    healthy: bool = True

class LoadBalancedAgentPool:
    """
    Maintains a pool of pre-warmed LangGraph/DeepAgent orchestrators and
    persistence handles (Redis checkpointer + Qdrant vector store) for high-volume
    concurrent requests.
    """

    def __init__(self, pool_size: int = 4):
        self.pool_size = max(1, pool_size)
        self._workers: list[AgentWorker] = []
        self._rr_counter = itertools.count()
        self._init_lock = asyncio.Lock()
        self._initialized = False

    @property
    def is_initialized(self) -> bool:
        return self._initialized and len(self._workers) > 0

    async def initialize(self) -> None:
        """Initializes all worker partitions once on server startup."""
        if self._initialized:
            return

        async with self._init_lock:
            if self._initialized:
                return

            logger.info("Initializing LoadBalancedAgentPool with %d workers...", self.pool_size)

            async def _build_worker(idx: int) -> AgentWorker:
                quatrant_store, redis_cp = await MemoryHandles().build_store()
                worker_agent = order_orchestrator(
                    redis_cp=redis_cp,
                    quatrant_store=quatrant_store,
                )
                return AgentWorker(
                    worker_id=idx,
                    agent=worker_agent,
                    redis_cp=redis_cp,
                    quatrant_store=quatrant_store,
                )

            # Build all agent & store instances concurrently at startup
            self._workers = await asyncio.gather(
                *(_build_worker(i) for i in range(self.pool_size))
            )
            self._initialized = True
            logger.info("LoadBalancedAgentPool ready (%d active workers).", len(self._workers))

    async def shutdown(self) -> None:
        """Gracefully closes underlying persistence connections on shutdown."""
        async with self._init_lock:
            for worker in self._workers:
                for store in (worker.redis_cp, worker.quatrant_store):
                    close_fn = getattr(store, "aclose", None) or getattr(store, "close", None)
                    if callable(close_fn):
                        try:
                            res = close_fn()
                            if asyncio.iscoroutine(res):
                                await res
                        except Exception as exc:
                            logger.warning(
                                "Error closing store on worker %d: %s", worker.worker_id, exc
                            )
            self._workers.clear()
            self._initialized = False

    def _select_worker(self, affinity_key: Optional[str] = None) -> AgentWorker:
        """
        Selects a healthy worker using least-connections with optional user/thread
        affinity so Redis/Qdrant cache locality is preserved under high load.
        """
        healthy_workers = [w for w in self._workers if w.healthy] or self._workers
        if not healthy_workers:
            raise RuntimeError("Agent pool is not initialized. Ensure _startup() ran.")

        if affinity_key:
            # Consistent bucket selection among least-loaded workers
            min_load = min(w.in_flight for w in healthy_workers)
            least_busy = [w for w in healthy_workers if w.in_flight <= min_load + 1]
            digest = int(hashlib.sha256(affinity_key.encode("utf-8")).hexdigest(), 16)
            return least_busy[digest % len(least_busy)]

        # Pure least-connections with round-robin tie-breaker
        rr_idx = next(self._rr_counter)
        return min(
            healthy_workers,
            key=lambda w: (w.in_flight, (w.worker_id - rr_idx) % len(healthy_workers)),
        )

    async def invoke(
        self,
        payload: dict,
        config: dict,
        context: dict,
        memory_digest: str = "",
        affinity_key: Optional[str] = None,
    ) -> Any:
        """Dispatches an async agent invocation across the load-balanced pool with failover."""
        if not self._initialized:
            await self.initialize()

        worker = self._select_worker(affinity_key=affinity_key)
        worker.in_flight += 1
        try:
            #result  = await worker.agent.ainvoke(payload, config=config, context=context)
            result = await orchestrate_async(
                payload,
                memory_digest=memory_digest,
                agent=worker.agent,
                thread_id=config.get("configurable", {}).get("thread_id", ""),
                ofbiz_token=config.get("ofbiz_token", ""),
            )
            print("Usage Meta data : ", result)
            return result
        except Exception as primary_exc:
            logger.warning(
                "Worker %d failed (%s); failing over to next available worker...",
                worker.worker_id,
                primary_exc,
            )
            worker.healthy = False
            fallback_candidates = [w for w in self._workers if w.worker_id != worker.worker_id]
            if not fallback_candidates:
                raise
            fallback = min(fallback_candidates, key=lambda w: w.in_flight)
            fallback.in_flight += 1
            try:
                #result = await fallback.agent.ainvoke(payload, config=config, context=context)
                result = await orchestrate_async(
                    payload,
                    memory_digest=memory_digest,
                    agent=fallback.agent,
                    thread_id=config.get("configurable", {}).get("thread_id", ""),
                    ofbiz_token=config.get("ofbiz_token", ""),
                )
                print(result)
                # Re-enable primary worker once transient error passes
                worker.healthy = True
                return result
            finally:
                fallback.in_flight = max(0, fallback.in_flight - 1)
        finally:
            worker.in_flight = max(0, worker.in_flight - 1)


# Global singleton pool & legacy references initialized once at FastAPI startup
agent_pool = LoadBalancedAgentPool(pool_size=AGENT_POOL_SIZE)
agent = None
redis_cp = None
quatrant_store = None


async def _startup():
    """
    Called once when the API server starts up (from server.py).
    Pre-warms the load-balanced agent and persistence store pool.
    """
    global agent, redis_cp, quatrant_store
    await agent_pool.initialize()
    # Expose primary worker handles for backward compatibility if referenced directly
    primary = agent_pool._workers[0]
    agent = primary.agent
    redis_cp = primary.redis_cp
    quatrant_store = primary.quatrant_store


async def _shutdown():
    """Called once when the API server shuts down (from server.py)."""
    await agent_pool.shutdown()


# ---------------------------------------------------------------------------
# LANGGRAPH STATE & ROUTERS
# ---------------------------------------------------------------------------
class OfbizState(TypedDict, total=False):
    question: str          # user question
    knowledge: str         # ofbiz knowledge files content
    reply: Any             # formatted reply returned to caller
    ofbiztoken: str        # access/basic token
    refreshtoken: str      # refresh token
    response: Any          # response payload from MCP harness layer
    action_type: Literal["AUTHENTICATE", "CHAT", "VALIDATE_TOKEN", "ASSISTANT", "REFRESHTOKEN", "UNKNOWN"]
    authendicated: bool
    token_verified: bool
    user_id: Optional[str]
    memory_digest: str      # NEW — the compressed carry-over


def wf_router(state: OfbizState):
    action = state.get("action_type", "UNKNOWN")
    if action == "AUTHENTICATE":
        return "auth_"
    elif action == "VALIDATE_TOKEN":
        return "validate_"
    elif action == "ASSISTANT":
        return "assistant_"
    elif action == "CHAT":
        return "chat_"
    elif action == "REFRESHTOKEN":
        return "refreshtoken_"
    else:
        return "fallback_route_"



## Decision Flows
def validate_flow(state: OfbizState) -> str:
    response = state.get("response")
    token_verified = state.get("token_verified")
    print("state,token_verified  = ",state,token_verified)
    if token_verified == True:
        print("inside chat_")
        state["token_verified"] = True
        return "chat"
    state["response"] =  {"authendicated": "False", "reason": "Authendication failed."}
    state["token_verified"] =  False
    return "END"

def assitant_flow(state: OfbizState) -> Command:
    token_verified = state.get("token_verified")
    print("assitant_flow - token_verified = ",token_verified)
    if not token_verified:
        print("inside validation")
        return Command(goto="validateToken")
    print("inside chat")
    return Command(        
        update={"token_verified": True},
        goto="chat_",
    )


# ---------------------------------------------------------------------------
# GRAPH NODES
# ---------------------------------------------------------------------------
async def ofbiz_getToken(state: OfbizState):
    async with OFBIZ_MCP_CLIENT as client:
        ofbiztoken = state.get("ofbiztoken", "")
        token = ofbiztoken.removeprefix("Basic ")
        # Health check of DB server
        mcp_result = await client.call_tool("ofbizserver_ofbiz_db_healthz")
        tool_output = mcp_result.content[0].text if mcp_result.content else "{Success}"
        if tool_output == "{Success}" or json.loads(tool_output).get("postgres_healthy") == "false":
            return {
                "authendicated": False,
                "response": {"authendicated": "False", "reason": "Authentication source connection failed."},
            }
        mcp_result = await client.call_tool("ofbizserver_ofbiz_api_getToken", {"auth": token})
        tool_output = mcp_result.content[0].text if mcp_result.content else "{Success}"
        if tool_output == "{Success}" or json.loads(tool_output).get("data", "").get("access_token") == "":
            return {"response": {"authendicated": "False", "reason": "Authendication failed."}}

        result_ = json.loads(tool_output)
        result = {}
        result["statusCode"] = result_.get("statusCode")
        result["statusDescription"] = result_.get("statusDescription")
        result["successMessage"] = result_.get("successMessage")
        result["accesstoken"] = result_.get("data").get("access_token")
        result["refreshtoken"] = result_.get("data").get("refresh_token")
        result["authendicated"] = "True"
        result["reason"] = "Authendication is successful."
        return {"response": result}


async def ofbiz_validateToken(state: OfbizState):
    """Makes a validated API call to Apache OFBiz."""
    async with OFBIZ_MCP_CLIENT as client:
        ofbiztoken = state.get("ofbiztoken", "")
        await client.list_tools()
        mcp_result = await client.call_tool("ofbizserver_ofbiz_api_validateToken", {"ofbiztoken": ofbiztoken})
        tool_output = mcp_result.content[0].text if mcp_result.content else "{Success}"
        response = json.loads(tool_output)
        #print("validate response = ",response)
        # if not isinstance(response, (list, tuple)) or len(response) < 2 or response[1] != 200:
        if tool_output == "{Success}" or json.loads(tool_output).get("statusCode", "") != 200:
            return {"response": {"authendicated": "False", "reason": "Authendication failed."}}            
    return {"response": response, "token_verified": True}


async def ofbiz_refreshToken(state: OfbizState):
    """Refreshes an expired OFBiz access token using the refresh token."""
    async with OFBIZ_MCP_CLIENT as client:
        refreshtoken = state.get("refreshtoken", "")
        await client.list_tools()
        mcp_result = await client.call_tool("ofbizserver_ofbiz_api_refreshToken", {"refreshtoken": refreshtoken})
        tool_output = mcp_result.content[0].text if mcp_result.content else "{Success}"
        response = json.loads(tool_output)
        if not isinstance(response, (list, tuple)) or len(response) < 2 or response[1] != 200:
            return {"response": {"authendicated": "False", "reason": "Authendication failed."}}
    return {"response": response}


async def ofbiz_assistant(state: OfbizState):
    """Executes the user query across the load-balanced agent & persistence pool."""
    user_id = state.get("user_id") or "anonymous"
    question = state.get("question", "")
    ofbiz_token = state.get("ofbiztoken", "")
    
    thread_id = f"user:{user_id}:o2c"
    cfg = {
        "configurable": {"thread_id": thread_id},
        "ofbiz_token": ofbiz_token,
    }

    # Route request through the load-balanced agent & store pool
    out = await agent_pool.invoke(
        payload= question,
        config=cfg,
        context={"user_id": user_id},
        memory_digest=state.get("memory_digest", ""),
        affinity_key=thread_id,
    )
    print("ofbiz_assistant - out = ",out)
    reply_content =  out #out["messages"][-1].content
    return {"response": reply_content,"statusCode" : 200}


async def fallback_node(state: OfbizState):
    return {"response": {"authendicated": "False", "reason": "Unsupported workflow action."}}


# ---------------------------------------------------------------------------
# 3. BUILD & COMPILE THE LANGGRAPH WORKFLOW
# ---------------------------------------------------------------------------
workflow = StateGraph(OfbizState)

workflow.add_node("authenticate", ofbiz_getToken)
workflow.add_node("validateToken", ofbiz_validateToken)
workflow.add_node("refreshToken", ofbiz_refreshToken)
workflow.add_node("chat", ofbiz_assistant)
workflow.add_node("assistant", assitant_flow)
workflow.add_node("fallback", fallback_node)

workflow.add_conditional_edges(
    START,
    wf_router,
    {
        "auth_": "authenticate",
        "validate_": "validateToken",
        "assistant_": "assistant",
        "chat_": "chat",
        "refreshtoken_": "refreshToken",
        "fallback_route_": "fallback",
    },
)

workflow.add_edge("authenticate", END)
workflow.add_edge("refreshToken", END)
workflow.add_edge("chat", END)
workflow.add_edge("assistant", END)
workflow.add_edge("fallback", END)
workflow.add_conditional_edges(
    "validateToken",
    validate_flow
   
)

# Compile the graph
app = workflow.compile()