from .ofbiz_mcp.tools import load_tools
import os


def _csv(name: str) -> list[str]:
    return [v.strip() for v in os.environ.get(name, "").split(",") if v.strip()]

def loadModuleBasedTools():        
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

loadModuleBasedTools()