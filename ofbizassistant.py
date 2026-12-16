"""
OFBiz Assistant - Order-to-Cash Agent with Token Management and MCP Integration

This module provides a comprehensive agent for OFBiz ERP assistance, including:
- Chat interface with token management
- MCP server integration for domain knowledge retrieval
- Knowledge evaluation using domain-specific tools
- Order-to-Cash workflow support
"""

from fastapi import FastAPI, Request, HTTPException
from typing import Optional
import uvicorn
import os
import json
import asyncio
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage, SystemMessage
from knowledge_eval.domainkn import get_domain_knowledge

# Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8088/mcp")
OFBIZ_BASE_URL = os.getenv("OFBIZ_BASE_URL", "https://localhost:8443/rest")
OFBIZ_API_KEY = os.getenv("OFBIZ_API_KEY", "")

# Token management configuration
TOKEN_LIMIT = 1024 * 1024  # 1MB max tokens per request


class ChatRequest(BaseModel):
    """Request model for chat API"""
    query: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    """Response model for chat API"""
    target_url: str
    domain: Optional[str] = None
    message: str = ""
    token_usage: dict = {}

# FastAPI app initialization
app = FastAPI(
    title="OFBiz Assistant API",
    description="Order-to-Cash assistance agent with MCP integration and token management"
)

@app.post("/route")
async def route_request(request: dict):
    """Route request to appropriate endpoint based on domain"""
    domain = request.get("domain", "orders")
    
    if domain == "orders":
        return {"target": "http://localhost:8089"}
    elif domain == "purchaseorder":
        return {"target": "http://localhost:8088"}
    else:
        raise HTTPException(status_code=404, detail=f"Unknown domain: {domain}")


@app.post("/chat")
async def chat(request: ChatRequest):
    """Chat endpoint with token management and MCP integration"""
    query = request.query
    
    if not query:
        return {"error": "No query provided"}, 400
    
    # Initialize token tracking
    token_usage = {
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0
    }
    
    try:
        # Step 1: Get domain knowledge from MCP server
        domain = await get_domain_knowledge(query)
        
        if domain == "orders":
            target_url = "http://localhost:8089"
            domain_name = "orders"
        elif domain == "purchaseorder":
            target_url = "http://localhost:8088"
            domain_name = "purchaseorder"
        else:
            raise HTTPException(status_code=404, detail=f"Unknown domain for query: {query}")
        
        # Step 2: Build chat message with token usage tracking
        message_content = f"""You are an OFBiz Order-to-Cash assistant.

**Available Domains:**
- orders (default) - General order management
- purchaseorder - Purchase order processing

**Task:** Answer the user's question about their order or purchase order.

**Token Usage Tracking:**
- Input tokens: {token_usage['input_tokens']}
- Output tokens: {token_usage['output_tokens']}
- Total tokens: {token_usage['total_tokens']}"""
        
        # Step 3: Send message with token tracking
        return {"target": target_url, "domain": domain_name, "message": message_content}, 200
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




# Context manager for async operations
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    # Startup
    print("Starting OFBiz Assistant...")
    
    # Initialize token tracking
    token_usage = {
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0
    }
    
    yield
    
    # Shutdown
    print("Shutting down OFBiz Assistant...")


app.add_event_listener("startup", lifespan)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8087)
