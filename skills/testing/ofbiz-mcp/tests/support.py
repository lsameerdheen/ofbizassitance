"""Shared setup for the OFBiz MCP test skill.

The production package lives under ``ofbiz-mcp/src/apiserver``. ``client.py``
imports ``ToolError`` from ``.app``, which imports ``fastmcp``; that dependency is
not needed to test the HTTP contract. When ``fastmcp`` is not installed we
register the smallest possible shim so the real client code can be imported.
The tests never exercise FastMCP itself.
"""
from __future__ import annotations

import sys
import types
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
APISERVER = REPO_ROOT / "ofbiz-mcp" / "src" / "apiserver"
TOOLS_DIR = APISERVER / "ofbiz_mcp" / "tools"

USING_FASTMCP_SHIM = False
_RUNTIME_READY = False


def _install_fastmcp_shim() -> None:
    global USING_FASTMCP_SHIM
    if "fastmcp" in sys.modules:
        return

    package = types.ModuleType("fastmcp")
    package.__path__ = []

    class FastMCP:  # pragma: no cover - only used when the real package is absent
        def __init__(self, *args, **kwargs):
            self.name = args[0] if args else kwargs.get("name", "mcp")

        def tool(self, *args, **kwargs):
            return lambda fn: fn

        def http_app(self, *args, **kwargs):
            return object()

        def run(self, *args, **kwargs):
            return None

        def enable(self, *args, **kwargs):
            return None

    class ToolError(Exception):
        pass

    exceptions = types.ModuleType("fastmcp.exceptions")
    exceptions.ToolError = ToolError

    package.FastMCP = FastMCP
    package.exceptions = exceptions
    package.ToolError = ToolError

    sys.modules["fastmcp"] = package
    sys.modules["fastmcp.exceptions"] = exceptions
    USING_FASTMCP_SHIM = True


def ensure_runtime() -> None:
    """Make ``ofbiz_mcp`` importable without installing the full server stack."""
    global _RUNTIME_READY
    if _RUNTIME_READY:
        return
    if str(APISERVER) not in sys.path:
        sys.path.insert(0, str(APISERVER))
    try:  # real dependency wins when present
        import fastmcp  # noqa: F401
    except ModuleNotFoundError:
        _install_fastmcp_shim()
    _RUNTIME_READY = True
