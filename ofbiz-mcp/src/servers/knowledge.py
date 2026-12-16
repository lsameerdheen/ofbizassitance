"""server.py — 15 OKF tools exposed as a FastMCP server backed by DuckDB."""
from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from ..okf_duckdb.okf_catalog import OKFCatalog
from ..okf_duckdb.okf_ingest import OKFCatalogBuilder, build_catalog_from_env
from ..okf_duckdb.okf_store import build_storage_from_env

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")

logger = logging.getLogger("okf.duckdb")

_CATALOG: OKFCatalog | None = None

def get_catalog() -> OKFCatalog:
    global _CATALOG
    if _CATALOG is None:
        db_path = os.getenv("OKF_DUCKDB", "./data/duckdb/okf.duckdb")
        _CATALOG = OKFCatalog(db_path, read_only=True)
    return _CATALOG


@asynccontextmanager
async def lifespan(server):
    # Build / refresh the DuckDB catalog exactly once per process.
    db_path = await anyio.to_thread.run_sync(build_catalog_from_env)
    logger.info("DuckDB catalog ready: %s", db_path)

    stop = asyncio.Event()
    interval = int(os.getenv("OKF_REFRESH_SECONDS", "0"))
    task = None

    if interval > 0:
        async def refresher():
            while not stop.is_set():
                try:
                    await asyncio.wait_for(stop.wait(), timeout=interval)                    
                except asyncio.TimeoutError:
                    builder = OKFCatalogBuilder(
                        build_storage_from_env(), db_path,
                        lazy_bodies=os.getenv("OKF_LAZY_BODIES", "0") == "1")
                    stats = await anyio.to_thread.run_sync(builder.refresh)
                    builder.con.close()
                    if any(stats[k] for k in ("added", "updated", "removed")):
                        logger.info("DuckDB refresh: %s", stats)

        task = asyncio.create_task(refresher())

    try:
        yield {"catalog": get_catalog()}
    finally:
        stop.set()
        if task:
            await task
        logger.info("OKF shutdown")


mcp = FastMCP(
    name="OFBiz OKF (DuckDB)",
    instructions=(
        "You have access to the OFBiz ERP knowledge base in Open Knowledge "
        "Format, queryable via a DuckDB catalog. Start with list_domains or "
        "list_tags. Use list_docs or graph_search to locate concepts, then "
        "get_doc (pass no path to receive all domain documents at once). "
        "Use graph_* tools to explore links, trace paths, check integrity, "
        "or assemble context. Never guess table names — look them up."
    ),
    lifespan=lifespan,
)


# ── 1. list_tags ──────────────────────────────────────────────────────────
@mcp.tool
def list_tags() -> list[dict]:
    """List every tag with its document count. Call first to discover domains."""
    print("called-list_tags()")
    return get_catalog().list_tags()


# ── 2. list_docs ──────────────────────────────────────────────────────────
@mcp.tool
def list_docs(tag: str | None = None, type: str | None = None,
              domain: str | None = None, prefix: str | None = None,
              limit: int = 100, offset: int = 0) -> dict:
    """Lightweight metadata search. Filters: tag, type, domain, path prefix."""
    return get_catalog().list_docs(tag, type, domain, prefix,
                                   max(1, min(limit, 500)), max(0, offset))


# ── 3. get_doc ────────────────────────────────────────────────────────────
@mcp.tool
def get_doc(path: str | None = None, with_body: bool = True, domain: str | None = None) -> dict | list:
    """Fetch one document. If `path and domain` is omitted, returns ALL domain documents."""
    try:
        return get_catalog().get_doc(path, with_body,domain)
    except KeyError:
        raise ToolError(f"OKF document not found: {path}")


# ── 4. validate_doc ───────────────────────────────────────────────────────
@mcp.tool
def validate_doc(path: str | None = None) -> dict:
    """Validate one document, or all documents if `path` is omitted."""
    return get_catalog().validate_doc(path)


# ── 5. get_index ──────────────────────────────────────────────────────────
@mcp.tool
def get_index() -> dict:
    """Return the OKF index.md plus bundle statistics."""
    return get_catalog().get_index()


# ── 6. get_log ────────────────────────────────────────────────────────────
@mcp.tool
def get_log(limit: int = 100) -> dict:
    """Return entries parsed from log.md, newest first."""
    return get_catalog().get_log(max(1, min(limit, 1000)))


# ── 7. graph_concept ──────────────────────────────────────────────────────
@mcp.tool
def graph_concept(path: str, with_neighbours: bool = True) -> dict:
    """Get one concept plus its outgoing and incoming links."""
    try:
        return get_catalog().graph_concept(path, with_neighbours)
    except KeyError:
        raise ToolError(f"OKF document not found: {path}")


# ── 8. graph_relationships ────────────────────────────────────────────────
@mcp.tool
def graph_relationships(path: str | None = None,
                        direction: str = "both") -> dict:
    """List edges. `path=None` lists all edges; direction: out / in / both."""
    if direction not in ("out", "in", "both"):
        raise ToolError("direction must be 'out', 'in', or 'both'")
    return get_catalog().graph_relationships(path, direction)


# ── 9. graph_trace ────────────────────────────────────────────────────────
@mcp.tool
def graph_trace(src: str, dst: str, max_depth: int = 6) -> dict:
    """Find up to 5 link paths from `src` to `dst` (cycle-safe recursive CTE)."""
    return get_catalog().graph_trace(src, dst, max(1, min(max_depth, 10)))


# ── 10. graph_search ──────────────────────────────────────────────────────
@mcp.tool
def graph_search(query: str, limit: int = 50) -> dict:
    """Search concept titles, descriptions, and paths (case-insensitive)."""
    return get_catalog().graph_search(query, max(1, min(limit, 500)))


# ── 11. graph_integrity ───────────────────────────────────────────────────
@mcp.tool
def graph_integrity() -> dict:
    """Report broken links and orphan documents."""
    return get_catalog().graph_integrity()


# ── 12. graph_coverage ────────────────────────────────────────────────────
@mcp.tool
def graph_coverage() -> dict:
    """Per-domain and per-type document coverage."""
    return get_catalog().graph_coverage()


# ── 13. graph_context ─────────────────────────────────────────────────────
@mcp.tool
def graph_context(path: str, depth: int = 2,
                  max_chars: int = 20000) -> dict:
    """Assemble the BFS link-neighbourhood of a concept, token-budgeted."""
    return get_catalog().graph_context(
        path, max(1, min(depth, 5)), max(1000, max_chars))


# ── 14. list_domains ──────────────────────────────────────────────────────
@mcp.tool
def list_domains() -> dict:
    """List all OKF domains with doc and table counts."""
    return get_catalog().list_domains()


# ── 15. list_tables ───────────────────────────────────────────────────────
@mcp.tool
def list_tables(domain: str | None = None,
                limit: int = 500, offset: int = 0) -> dict:
    """List table documents, optionally filtered by domain."""
    return get_catalog().list_tables(domain, max(1, min(limit, 1000)),
                                     max(0, offset))


# ── entry point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    transport = os.getenv("OKF_TRANSPORT", "stdio").lower()
    if transport == "http":
        mcp.run(transport="http",
                host=os.getenv("OKF_HOST", "0.0.0.0"),
                port=int(os.getenv("OKF_PORT", "8077")),
                path=os.getenv("OKF_PATH", "/mcp"))
    else:
        mcp.run()