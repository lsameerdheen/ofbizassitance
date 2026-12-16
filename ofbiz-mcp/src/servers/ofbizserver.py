"""server.py — 15 OKF tools exposed as a FastMCP server backed by DuckDB."""
from __future__ import annotations
import base64

import asyncio
import logging
import os
from typing import Dict,Any
import aiohttp
import asyncpg
from contextlib import asynccontextmanager
from pathlib import Path
import anyio
import types
import httpx
import requests
import json
import os

from fastmcp import FastMCP
from fastmcp import Client
from fastmcp.exceptions import ToolError
from fastmcp.server.providers.proxy import ProxyClient, ProxyProvider

from ..security.jwtmanager import  EnterpriseJWTTokenManager,TokenExpiredError,InvalidTokenError

from ..security.authendicate import Authendicate
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


base_dir = os.path.dirname(os.path.abspath(__file__))
private_file_path = os.path.join(base_dir, "..", "security", "private.pem")
public_file_path = os.path.join(base_dir, "..", "security", "public.pem")

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

with open(private_file_path, "wb") as f:
    f.write(key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()
    ))

with open(public_file_path, "wb") as f:
    f.write(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo
    ))

def load_private_pem(file_path: str, password: bytes | None = None):
    with open(file_path, "rb") as key_file:
        return serialization.load_pem_private_key(
            key_file.read(),
            password=password  # Only needed if the private key is encrypted
        )

def load_public_pem(file_path: str):
    with open(file_path, "rb") as key_file:
        return serialization.load_pem_public_key(key_file.read())

# 1. Initialization (usually configured via Dependency Injection or app startup)
token_manager = EnterpriseJWTTokenManager(
    issuer="https://yourcompany.com",
    audience="://yourcompany.com",
    auth0_domain ="localhost",
    private_key_pem=load_private_pem(private_file_path),  # Asymmetric signing (RS256/ES256)
    public_key_pem=load_public_pem(public_file_path),
    #access_token_ttl_minutes=15,
    #refresh_token_ttl_days=7,
    #redis_client=redis_conn  # Used for token blacklisting/revocation
)

OFBIZ_BASE_URL = os.getenv("OFBIZ_BASE_URL", "https://localhost:8443").rstrip("/")
# ofbizserver paths are relative to the REST root (/auth/..., /api/...),
# while client.py and .env.example keep /rest inside OFBIZ_*_PATH. Normalize
# both conventions to a single base that ends in /rest.
if not OFBIZ_BASE_URL.endswith("/rest"):
    OFBIZ_BASE_URL += "/rest"
OFBIZ_API_KEY = os.getenv("OFBIZ_API_KEY", "")
POSTGRES_DSN = os.getenv("POSTGRES_DSN", "postgresql://ofbiz:ofbiz@localhost:5432/ofbiz")

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")

logger = logging.getLogger("ofbiz.server.mcp")

@asynccontextmanager
async def lifespan(server):
    """
    Async context manager that verifies Apache OFBiz API and PostgreSQL 
    are reachable before yielding active client sessions/connections.
    """   
    logger.info("ofBiz API catalog ready: %s", OFBIZ_BASE_URL)
    stop = asyncio.Event()
    interval = int(os.getenv("OFBIZ_API_SERVER_HEALTHCHECK_INTERVAL", "60"))  # seconds
    task = None
    status: Dict[str, Any] = {
        "ofbiz_healthy": False,
        "postgres_healthy": False,
        "errors": []
    }
    if interval > 0:
        async def refresher():
            while not stop.is_set():
                try:
                    await asyncio.wait_for(stop.wait(), timeout=interval)                    
                except asyncio.TimeoutError:                   
                    async def check_ofbiz():
                        # verify=False is often needed for local OFBiz dev setups using self-signed certs
                        async with httpx.AsyncClient(verify=False, timeout=interval) as client:
                            try:
                                # Replace with a lightweight OFBiz REST endpoint or health ping URL
                                response = await client.get(OFBIZ_BASE_URL)
                                # Consider 2xx, 3xx, or 401/403 (server is up, just needs auth) as reachable
                                if response.status_code < 500:
                                    status["ofbiz_healthy"] = True
                                else:
                                    status["errors"].append(f"OFBiz returned HTTP {response.status_code}")
                            except httpx.RequestError as exc:
                                status["errors"].append(f"OFBiz connection failed: {exc}")

                    async def check_postgres():
                        conn = None
                        try:
                            conn = await asyncio.wait_for(asyncpg.connect(POSTGRES_DSN), timeout=interval)
                            # Execute a lightweight query to confirm the DB accepts commands
                            result = await conn.fetchval("SELECT 1")
                            if result == 1:
                                status["postgres_healthy"] = True
                        except Exception as exc:
                            status["errors"].append(f"PostgreSQL connection failed: {exc}")
                        finally:
                            if conn:
                                await conn.close()

                    # Run both checks concurrently
                    await asyncio.gather(check_ofbiz(), check_postgres())

                    # Optional: Raise an exception immediately if either service is down
                    if not (status["ofbiz_healthy"] and status["postgres_healthy"]):
                        raise ConnectionError(f"Service health check failed: {status['errors']}")
        task = asyncio.create_task(refresher())
    try:
        # Yield status dict to the 'async with' block
        yield status
    finally:
        # Place any post-execution cleanup logic here if needed
        pass    
        

# 2. Define the Microsoft Postgres MCP server configuration
postgres_config = {
    "mcpServers": {
        "postgres": {
            "command": "npx",
            "args": ["-y", "@microsoft/postgres-mcp", "run"],
            # Optional: Include 'env' only if running headless without a saved keyring profile.
            # Note: FastMCP stdio subprocesses do not inherit shell env vars automatically.
            "env": {
                "POSTGRES_MCP_CONNECTION_STRING": os.environ.get(
                    "POSTGRES_MCP_CONNECTION_STRING", POSTGRES_DSN
                ),
                
            },
        }
    }
}

# 3. Create the proxy and mount it onto your FastMCP server

postgres_proxy = FastMCP("OfBizPostgresProxy")
postgres_proxy.add_provider(
    ProxyProvider(
        lambda: ProxyClient(postgres_config, mode="legacy")
    )
)

mcp = FastMCP(
    name="OFBiz API Proxy & PostgreSQL Proxy",
    instructions=(
        "You have access to the OFBiz API  Server and PostgreSQL database. Start with list_domains or "
        "list_tables to explore the available data. Use the provided API and database connections to query and retrieve information as needed."
        "Never guess table names or API endpoints — look them up using the provided tools."        
        
    ),
    lifespan=lifespan,
)

mcp.mount(postgres_proxy,  namespace="ofbizpostgres")  # Mount the PostgreSQL proxy under the 'postgres' namespace

# ──  Healthz (OfBiz API Server) ──────────────────────────────────────────────────────────
@mcp.tool
async def ofbiz_api_healthz() -> str:
    """Makes a  health API call to Apache OFBiz."""  
    print(f"Validating OFBiz health")
    endpoint_path = "/api/openapi.json"  # Replace with the actual endpoint for token validation
    method = "POST"  # Use POST for token validation
    url = f"{OFBIZ_BASE_URL}{endpoint_path}"  
    headers = {
        "Content-Type": "application/json",
        "accept": "application/json"       
    }
    response = requests.get(url, headers=headers, verify=False)
    print(f"OFBiz API response status: {response.status_code}, body: {response.text}")
    return response

# ──  Healthz (OfBiz API Server) ──────────────────────────────────────────────────────────
@mcp.tool
async def ofbiz_db_healthz() -> str:
    """Makes a db health call of Apache OFBiz."""  
    print(f"Validating OFBiz DB health")
    conn = await asyncio.wait_for(asyncpg.connect(POSTGRES_DSN), timeout=60)
    # Execute a lightweight query to confirm the DB accepts commands
    result = await conn.fetchval("SELECT 1")
    postgres_healthy = "false"
    if result == 1:
        postgres_healthy =  "true"
    
    response = {"postgres_healthy" :postgres_healthy }
    print(f"OFBiz DB response status: {response}")
    return json.dumps(response)

# ──  validateToken (OfBiz API Server) ──────────────────────────────────────────────────────────
@mcp.tool
def  ofbiz_api_validateToken(ofbiztoken: str) -> Any:
  """Makes a validated API call to Apache OFBiz."""  
  print(f"Validating OFBiz token: {ofbiztoken}")
  endpoint_path = "/auth/validate-token"  # Replace with the actual endpoint for token validation
  method = "POST"  # Use POST for token validation
  url = f"{OFBIZ_BASE_URL}{endpoint_path}"  
  headers = {
      "Content-Type": "application/json",
      "accept": "application/json",
      "Validate-Token":ofbiztoken # Assuming the token is passed in the payload,
  }
  response = requests.post(url, headers=headers, verify=False)
  print(f"OFBiz API response status: {response.status_code}, body: {response.text}")
  return response.text

# ── 1. validateToken (OfBiz DB Server) ──────────────────────────────────────────────────────────
@mcp.tool
def  ofbiz_db_validateToken(ofbiztoken: str) -> Any:
    """Makes a validated via db call of Apache OFBiz."""  
    print(f"Validating OFBiz token: {ofbiztoken}")
    # Validating an Incoming Request (inside API middleware/dependency)
    try:
        decoded_payload = token_manager.validate_token(
            token=ofbiztoken            
        )
        current_user_id = decoded_payload["sub"]
        print("current_user_id = ",current_user_id)
    except TokenExpiredError:
        return {"error": "Access token expired"}, 401
    except InvalidTokenError as e:
        return {"error": f"Unauthorized: {str(e)}"}, 401
    
    print("Return value = ",current_user_id)
    return  {"status": "success", "user" : f"Autherised user : {current_user_id}"}, 200

# ──  validateToken (OfBiz API Server) ──────────────────────────────────────────────────────────
@mcp.tool
def  ofbiz_api_refreshToken(ofbiztoken: str) -> Any:
  """Makes a validated API call to Apache OFBiz."""  
  print(f"Validating OFBiz token: {ofbiztoken}")
  endpoint_path = "/auth/refresh-token"  # Replace with the actual endpoint for token validation
  method = "POST"  # Use POST for token validation
  url = f"{OFBIZ_BASE_URL}{endpoint_path}"  
  headers = {
      "Content-Type": "application/json",
      "accept": "application/json",
      "Validate-Token":ofbiztoken # Assuming the token is passed in the payload,
  }
  response = requests.post(url, headers=headers, verify=False)
  print(f"OFBiz API response status: {response.status_code}, body: {response.text}")
  return response.text

# ── 1. validateToken (OfBiz DB Server) ──────────────────────────────────────────────────────────
@mcp.tool
def  ofbiz_db_refreshToken(refreshtoken: str) -> Any:
    """Makes a validated via db call of Apache OFBiz."""  
    print(f"Validating OFBiz token: {ofbiztoken}")
    # Validating an Incoming Request (inside API middleware/dependency)
    try:
        response = token_manager.refresh_auth0_token(
            token=ofbiztoken            
        )
        #current_user_id = decoded_payload["sub"]
        #print("current_user_id = ",current_user_id)
        return response;
    except TokenExpiredError:
        return {"error": "Access token expired"}, 401
    except InvalidTokenError as e:
        return {"error": f"Unauthorized: {str(e)}"}, 401
    except  Exception as exp:
        return {"error": f"Unauthorized: {str(e)}"}, 401

  # ──  get Token (OfBiz API Server) ──────────────────────────────────────────────────────────
@mcp.tool
def  ofbiz_api_getToken(auth: str) -> Any:
  """Makes a user validate and gettoken API call to Apache OFBiz."""  
  print(f"getToken from ofbiz api server OFBiz auth: {auth}")
  endpoint_path = "/auth/api/token"  # Replace with the actual endpoint for token validation  
  url = f"{OFBIZ_BASE_URL}{endpoint_path}" 
  authorization = "Basic " + auth
  headers = {
      "Content-Type": "application/json",
      "accept": "application/json" ,
      "Authorization" :  authorization  
  }
  print("Get Token API URL: ",url)
  response = requests.post(url, headers=headers, verify=False)  
  print(f"OFBiz API response status: {response.status_code}, body: {response.text}")
  return response.text

  # ──  get Token (OfBiz DB Server) ──────────────────────────────────────────────────────────
@mcp.tool
async def ofbiz_db_getToken(auth: str):
    # 2. Split on the first colon (in case the password itself contains a colon)
    # 1. Decode the Base64 string into bytes, then decode bytes to a UTF-8 string
    decoded_bytes = base64.b64decode(auth)
    decoded_str = decoded_bytes.decode("utf-8")
    username, password = decoded_str.split(":", 1)
    print(f"Username: {username}")
    print(f"Password: {password}")
    conn = None
    status={}
    try:
        conn = await asyncio.wait_for(asyncpg.connect(POSTGRES_DSN), timeout=60)
        # Execute a lightweight query to confirm the DB accepts commands
        result = await conn.fetchval("SELECT 1")
        if result == 1:
            status["postgres_healthy"] = True
        auth_result = await Authendicate.authendicate_ofbiz_user(conn,username,password)
        print("auth_result" , auth_result)
        if auth_result["authendicated"] == True:
            # 2. Issuing Tokens (on successful user login)
            user_claims = {
                "sub": "user_98765",
                "email": "jane.doe@yourcompany.com",
                "roles": ["admin", "billing_manager"],
                "tenant_id": "org_123"
            }
            print("token_manager = ",token_manager)
            response = token_manager.create_token_pair(subject="OfbizToken",custom_claims=user_claims)
            # Returns: {"access_token": "eyJ...", "refresh_token": "def...", "expires_in": 900}

            # 3. Validating an Incoming Request (inside API middleware/dependency)
            #try:
            #    decoded_payload = token_manager.verify_access_token(
            #        token=incoming_bearer_token,
            #        required_roles=["billing_manager"]
            #    )
            #    current_user_id = decoded_payload["sub"]
            #except TokenExpiredError:
            #    return {"error": "Access token expired"}, 401
            #except InvalidTokenError as e:
            #    return {"error": f"Unauthorized: {str(e)}"}, 401

            # 4. Refreshing an Expired Access Token
            #new_tokens = token_manager.refresh_access_token(
            #    refresh_token=client_refresh_token
            #)

            # 5. Revoking a Token (on logout or security compromise)
            #token_manager.revoke_token(
            #    token_id=decoded_payload["jti"]  # JWT ID claim
            #)

            #print("response = ", response)
            return response;
        else:
            return {
                        "accesstoken": "",
                        "refreshtoken": "",
                        "token_type": "Bearer",
                        "expiresin": "",
                    }
            
    except Exception as exc:
        print(f"PostgreSQL connection failed: {exc}")
        return {
                    "accesstoken": "",
                    "refreshtoken": "",
                    "tokentype": "Bearer",
                    "expiresin": "",
        }
    finally:
        if conn:
            await conn.close()

    