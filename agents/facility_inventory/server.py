from fastapi import FastAPI, HTTPException, Annotated
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Literal
from fastapi import Header
import asyncio

app = FastAPI()

class CommonHeaders(BaseModel):
    ofbiztoken: str | None = None
    refreshtoken: str | None = None

class Turn(BaseModel):
    message: str
    user_id: str

@app.post("/route")
async def route_request(request: dict):
    domain = request.get("domain", "facility_inventory")
    if domain == "facility_inventory":
        return {"target": "http://localhost:8093"}
    else:
        raise HTTPException(status_code=404, detail=f"Unknown domain: {domain}")

@app.post("/chat")
async def chat(headers: Annotated[CommonHeaders, Header()] , turn: Turn):
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")
    # Placeholder implementation - in real system this would route to the agent workflow
    return {"target": "http://localhost:8093", "domain": "facility_inventory", "message": "placeholder"}

@app.post("/refresh")
async def refresh_token(headers: Annotated[CommonHeaders, Header()] , turn: Turn):
    if not headers.ofbiztoken and not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Unauthorized")
    # Placeholder implementation
    return {"target": "http://localhost:8093", "domain": "facility_inventory", "message": "placeholder"}

@app.post("/healthz")
async def healthz():
    return {"ok": True}