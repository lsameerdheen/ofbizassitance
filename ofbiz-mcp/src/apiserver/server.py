"""Main FastMCP server: imports every tool module, then serves them over HTTP stream.

Environment variables (see README.md):
  MCP_HOST            bind address (default 127.0.0.1)
  MCP_PORT            port (default 8000)
  MCP_PATH            endpoint path (default /mcp)
  MCP_ALLOWED_HOSTS   comma-separated host names clients may use;
                      required when MCP_HOST is not a loopback address
  MCP_ALLOWED_ORIGINS comma-separated browser origins to accept
  OFBIZ_MCP_MODULES   comma-separated modules to load (default: all)
  OFBIZ_MCP_TOOLS     comma-separated tool names to keep (default: all loaded)
"""

import logging
import os
import sys
from contextlib import asynccontextmanager, AsyncExitStack
from fastapi import FastAPI
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve()))

from .ofbiz_mcp.app import accounting_mcp
from .ofbiz_mcp.app import catalog_mcp
from .ofbiz_mcp.app import common_mcp
from .ofbiz_mcp.app import content_mcp
from .ofbiz_mcp.app import humanres_mcp
from .ofbiz_mcp.app import inventory_mcp
from .ofbiz_mcp.app import manufacturing_mcp
from .ofbiz_mcp.app import marketing_mcp
from .ofbiz_mcp.app import order_mcp
from .ofbiz_mcp.app import party_mcp
from .ofbiz_mcp.app import shipment_mcp
from .ofbiz_mcp.app import system_mcp
from .ofbiz_mcp.app import workeffort_mcp
from .ofbiz_mcp.tools import load_tools

LOOPBACK = ("127.0.0.1", "localhost", "::1")
log = logging.getLogger("ofbiz_mcp")

def _csv(name: str) -> list[str]:
    return [v.strip() for v in os.environ.get(name, "").split(",") if v.strip()]

loaded_accounting = load_tools(modules=["accounting"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_catalog = load_tools(modules=["catalog"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_common = load_tools(modules=["common"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_content = load_tools(modules=["content"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_humanres = load_tools(modules=["humanres"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_inventory = load_tools(modules=["inventory"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_manufacturing = load_tools(modules=["manufacturing"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_marketing = load_tools(modules=["marketing"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_order = load_tools(modules=["order"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_party = load_tools(modules=["party"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_shipment = load_tools(modules=["shipment"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_system = load_tools(modules=["system"], tools=_csv("OFBIZ_MCP_TOOLS"))
loaded_workeffort = load_tools(modules=["workeffort"], tools=_csv("OFBIZ_MCP_TOOLS"))

# Convert each FastMCP server to an ASGI app
accounting_app = accounting_mcp.http_app(path="/")
catalog_app = catalog_mcp.http_app(path="/")
common_app = common_mcp.http_app(path="/")
content_app= content_mcp.http_app(path="/")
humanres_app = humanres_mcp.http_app(path="/")
inventory_app = inventory_mcp.http_app(path="/")
manufacturing_app = manufacturing_mcp.http_app(path="/")
marketing_app = marketing_mcp.http_app(path="/")
order_app = order_mcp.http_app(path="/")
party_app = party_mcp.http_app(path="/")
shipment_app = shipment_mcp.http_app(path="/")
system_app = system_mcp.http_app(path="/")
workeffort_app = workeffort_mcp.http_app(path="/")

# Combine lifespans so every mounted MCP session manager starts cleanly
@asynccontextmanager
async def combined_lifespan(app: FastAPI):
    async with AsyncExitStack() as stack:
        await stack.enter_async_context(accounting_app.lifespan(app))
        await stack.enter_async_context(catalog_app.lifespan(app))
        await stack.enter_async_context(common_app.lifespan(app))
        await stack.enter_async_context(content_app.lifespan(app))
        await stack.enter_async_context(humanres_app.lifespan(app))
        await stack.enter_async_context(inventory_app.lifespan(app))
        await stack.enter_async_context(manufacturing_app.lifespan(app))
        await stack.enter_async_context(marketing_app.lifespan(app))
        await stack.enter_async_context(order_app.lifespan(app))
        await stack.enter_async_context(party_app.lifespan(app))
        await stack.enter_async_context(shipment_app.lifespan(app))
        await stack.enter_async_context(system_app.lifespan(app))
        await stack.enter_async_context(workeffort_app.lifespan(app))
        yield

# Create the main web application and mount each module on its own context path
app = FastAPI(title="Unified Web & MCP Server", lifespan=combined_lifespan)

app.mount("/mcp/accounting", accounting_app)
app.mount("/mcp/catalog", catalog_app)
app.mount("/mcp/common", common_app)
app.mount("/mcp/content", content_app)
app.mount("/mcp/humanres", humanres_app)
app.mount("/mcp/inventory", inventory_app)
app.mount("/mcp/manufacturing", manufacturing_app)
app.mount("/mcp/marketing", marketing_app)
app.mount("/mcp/order", order_app)
app.mount("/mcp/party", party_app)
app.mount("/mcp/shipment", shipment_app)
app.mount("/mcp/system", system_app)
app.mount("/mcp/workeffort", workeffort_app)

# regular REST API routes can live alongside them
@app.get("/health")
def health():
    return {"status": "ok"}

def main() -> None:
    host = os.environ.get("MCP_HOST", "").strip() or "127.0.0.1"
    port = int(os.environ.get("MCP_PORT", "").strip() or 8000)
    path = os.environ.get("MCP_PATH", "").strip() or "/mcp"
    allowed_hosts = _csv("MCP_ALLOWED_HOSTS")

    log.warning("Registered %d OFBiz accounting tools", len(loaded_accounting))
    log.warning("Registered %d OFBiz catalog tools", len(loaded_catalog))
    log.warning("Registered %d OFBiz common tools", len(loaded_common))
    log.warning("Registered %d OFBiz content tools", len(loaded_content))
    log.warning("Registered %d OFBiz humanres tools", len(loaded_humanres))
    log.warning("Registered %d OFBiz inventory tools", len(loaded_inventory))
    log.warning("Registered %d OFBiz manufacturing tools", len(loaded_manufacturing))
    log.warning("Registered %d OFBiz marketing tools", len(loaded_marketing))
    log.warning("Registered %d OFBiz order tools", len(loaded_order))
    log.warning("Registered %d OFBiz party tools", len(loaded_party))
    log.warning("Registered %d OFBiz shipment tools", len(loaded_shipment))
    log.warning("Registered %d OFBiz system tools", len(loaded_system))
    log.warning("Registered %d OFBiz workeffort tools", len(loaded_workeffort))

    print("Registered %d OFBiz accounting tools", len(loaded_accounting))
    print("Registered %d OFBiz catalog tools", len(loaded_catalog))
    print("Registered %d OFBiz common tools", len(loaded_common))
    print("Registered %d OFBiz content tools", len(loaded_content))
    print("Registered %d OFBiz humanres tools", len(loaded_humanres))
    print("Registered %d OFBiz inventory tools", len(loaded_inventory))
    print("Registered %d OFBiz manufacturing tools", len(loaded_manufacturing))
    print("Registered %d OFBiz marketing tools", len(loaded_marketing))
    print("Registered %d OFBiz order tools", len(loaded_order))
    print("Registered %d OFBiz party tools", len(loaded_party))
    print("Registered %d OFBiz shipment tools", len(loaded_shipment))
    print("Registered %d OFBiz system tools", len(loaded_system))
    print("Registered %d OFBiz workeffort tools", len(loaded_workeffort))

    if host not in LOOPBACK:
        if not allowed_hosts:
            sys.exit(f"MCP_HOST={host} is reachable from other machines: set MCP_ALLOWED_HOSTS.")
        log.warning(
            "This server does not authenticate clients. Anyone who can reach %s:%s can "
            "run OFBiz services as the configured user. Put an authenticating proxy "
            "in front of it.", host, port,
        )

    order_mcp.run(
        transport="http",
        host=host,
        port=port,
        path=path,
       # Plain JSON replies rather than SSE, because the full tools/list is large.
        json_response=True,
        # Off by default in FastMCP. Rejects unexpected Host and Origin headers.
        host_origin_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=_csv("MCP_ALLOWED_ORIGINS"),
    )


#if __name__ == "__main__":
#    main()
