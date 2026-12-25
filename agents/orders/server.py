import os
from fastapi import FastAPI, HTTPException, Header, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Annotated, Optional, Dict, Any
from agentworkflow import app as wf_agents
import uvicorn

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CommonHeaders(BaseModel):
    ofbiztoken: Optional[str] = None
    refreshtoken: Optional[str] = None
    Authorization: Optional[str] = None

class Turn(BaseModel):
    message: str
    user_id: str
    session_id: Optional[str] = None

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

@app.post("/auth")
async def auth(headers: Annotated[CommonHeaders, Header()]):
    """Authenticate with an OFBiz Basic token and return access/refresh tokens."""
    if not headers.Authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")

    wf_input = OfbizState(
        question="",
        knowledge=os.getenv("KNOWLEDGE_CONTENT", "OFBiz Order Manager documentation content..."),
        ofbiztoken=headers.Authorization,
        refreshtoken="",
        action_type="AUTHENTICATE",
        user_id="",
    )
    wf_response = await wf_agents.ainvoke(wf_input)

    response = wf_response.get("response") if isinstance(wf_response, dict) else None
    if isinstance(response, dict) and response.get("authendicated") == "False":
        raise HTTPException(status_code=401, detail="Invalid OFBiz token")
    return wf_response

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

def _reply_from(wf_response: dict) -> dict:
    """Normalise the workflow response into a UI-friendly reply payload."""
    result = wf_response.get("response") or {}
    if isinstance(result, dict):
        text = result.get("user_message") or result.get("reply") or result.get("message")
        if text:
            return {"reply": text, "result": result}
    return {"reply": result, "result": result}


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

    return _reply_from(wf_response)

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

    return wf_response

@app.get("/healthz")
@app.post("/healthz")
async def healthz():
    """
    Health check endpoint
    """
    return {"ok": True}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8089")))
