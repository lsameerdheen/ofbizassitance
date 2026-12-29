
import os

import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from fastmcp import FastMCP
from .servers import knowledge
from fastmcp.server import create_proxy
from pathlib import Path
from .servers.knowledge import mcp as knowledge_mcp
#from .okf_duckdb.weather import mcp as  weather_mcp
from .servers.ofbizserver import mcp as ofbiz_mcp
from .apiserver.server import app as ofbizapiserver

from .apiserver.ofbiz_mcp.app import accounting_mcp
from .apiserver.ofbiz_mcp.app import catalog_mcp
from .apiserver.ofbiz_mcp.app import common_mcp
from .apiserver.ofbiz_mcp.app import content_mcp
from .apiserver.ofbiz_mcp.app import humanres_mcp
from .apiserver.ofbiz_mcp.app import inventory_mcp
from .apiserver.ofbiz_mcp.app import manufacturing_mcp
from .apiserver.ofbiz_mcp.app import marketing_mcp
from .apiserver.ofbiz_mcp.app import order_mcp
from .apiserver.ofbiz_mcp.app import party_mcp
from .apiserver.ofbiz_mcp.app import shipment_mcp
from .apiserver.ofbiz_mcp.app import system_mcp
from .apiserver.ofbiz_mcp.app import workeffort_mcp
from .apiserver.ofbiz_mcp.tools import load_tools

# Initialize FastMCP Server
mcp = FastMCP(name="ofbiz-erp-mcp-server")

# Mount local Python scripts (file paths work directly)
mcp.mount(knowledge_mcp, namespace="ofbizknowledge")
mcp.mount(ofbiz_mcp, namespace="ofbizserver")
mcp.mount(accounting_mcp, namespace="accounting")
mcp.mount(catalog_mcp, namespace="catalog")
mcp.mount(common_mcp, namespace="common")
mcp.mount(content_mcp, namespace="content")
mcp.mount(humanres_mcp, namespace="humanres")
mcp.mount(inventory_mcp, namespace="inventory")
mcp.mount(manufacturing_mcp, namespace="manufacturing")
mcp.mount(marketing_mcp, namespace="marketing")
mcp.mount(order_mcp, namespace="order")
mcp.mount(party_mcp, namespace="party")
mcp.mount(shipment_mcp, namespace="shipment")
mcp.mount(system_mcp, namespace="system")
mcp.mount(workeffort_mcp, namespace="workeffort")

#DATA_DIR = Path("./data/extracted_files")
#DATA_DIR.mkdir(parents=True, exist_ok=True)

def _healthz(request):
    return JSONResponse({
        "status": "ok",
        "service": "ofbiz-mcp",
        "ofbiz_mode": os.getenv("OFBIZ_MODE", "local"),
    })


mcp_http_app = mcp.http_app(path="/mcp")
app = Starlette(
    routes=[Route("/healthz", _healthz), Mount("/", app=mcp_http_app)],
    lifespan=mcp_http_app.lifespan,
)

if __name__ == "__main__":
    # Honour PORT/MCP_PORT so the container and host use the same port.
    host = os.environ.get("MCP_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT") or os.environ.get("MCP_PORT") or "8000")
    uvicorn.run(app, host=host, port=port)