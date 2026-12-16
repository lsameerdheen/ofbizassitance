import os
from fastapi import FastAPI, HTTPException, Header, Body
from pydantic import BaseModel
from typing import Annotated, Optional, Dict, Any
from agentworkflow import app as wf_agents
import uvicorn

app = FastAPI()

class CommonHeaders(BaseModel):
    ofbiztoken: str
    refreshtoken: str

class Turn(BaseModel):
    message: str
    user_id: str

class OfbizState(BaseModel):
    question: str
    knowledge: str
    answer: Optional[str] = None
    ofbiztoken: str
    refreshtoken: str
    response: Optional[Dict[str, Any]] = None
    action_type: str
    user_id: str

class ResponseModel(BaseModel):
    target: str
    domain: str
    message: str

@app.post("/route")
async def route_request(request: Dict[str, Any]):
    """
    Route request to appropriate endpoint based on domain
    """
    domain = request.get("domain", "orders")

    if domain == "orders":
        return {"target": os.getenv("AGENT_PORT", "http://localhost:8089")}
    elif domain == "purchaseorder":
        return {"target": os.getenv("PURCHASEORDER_PORT", "http://localhost:8088")}
    else:
        raise HTTPException(status_code=404, detail=f"Unknown domain: {domain}")

@app.post("/chat")
async def chat(
    headers: Annotated[CommonHeaders, Header()], 
    turn: Turn
):
    """
    Chat endpoint with proper authorization and response formatting
    """
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")

    wf_input = OfbizState(
        question=turn.message,
        knowledge=os.getenv("KNOWLEDGE_CONTENT", "OFBiz Order Manager documentation content..."),
        ofbiztoken=headers.ofbiztoken,
        refreshtoken=headers.refreshtoken,
        action_type="ASSISTANT",
        user_id=turn.user_id
    )

    wf_response = await wf_agents.ainvoke(wf_input)

    return ResponseModel(
        target=os.getenv("AGENT_PORT", "http://localhost:8089"),
        domain="orders",
        message=wf_response["response"]["user_message"]
    )

@app.post("/refresh")
async def refresh_token(
    headers: Annotated[CommonHeaders, Header()], 
    turn: Turn
):
    """
    Refresh token endpoint with proper authorization
    """
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")

    wf_input = OfbizState(
        question=turn.message,
        knowledge=os.getenv("KNOWLEDGE_CONTENT", "OFBiz Order Manager documentation content..."),
        ofbiztoken=headers.ofbiztoken,
        refreshtoken=headers.refreshtoken,
        action_type="REFRESHTOKEN",
        user_id=turn.user_id
    )

    wf_response = await wf_agents.ainvoke(wf_input)

    return ResponseModel(
        target=os.getenv("AGENT_PORT", "http://localhost:8089"),
        domain="orders",
        message=wf_response["response"]["user_message"]
    )

@app.post("/healthz")
async def healthz():
    """
    Health check endpoint
    """
    return {"ok": True}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8089")))
