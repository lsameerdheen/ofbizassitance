"""Pytest bootstrap for the orders-domain tests.

The orders modules read required env vars at import time and ``agent.py``
opens an MCP connection at import. We install the same lightweight stubs the
offline agent test skill uses, so routing/guard-rail tests never need Redis,
Qdrant, OFBiz, an LLM or a running MCP server.

Live integration tests are opt-in via ``RUN_LIVE_MCP_TESTS=1``.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ORDERS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = ORDERS_DIR.parents[1]
SKILL_TESTS = REPO_ROOT / "skills" / "testing" / "ofbiz-agents" / "tests"

for _path in (str(ORDERS_DIR), str(SKILL_TESTS)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

os.environ.setdefault("REDIS_URL", "redis://127.0.0.1:6379/15")
os.environ.setdefault("QDRANT_URL", "http://127.0.0.1:6333")
os.environ.setdefault("OFBIZ_BASE_URL", "https://localhost:8443")
os.environ.setdefault("SYSTEMONE_API_URL", "http://127.0.0.1:9931/v1/systemone")
os.environ.setdefault("SYSTEMONE_MODEL", "laya")

import pytest  # noqa: E402

import support  # noqa: E402  (from SKILL_TESTS)

support.bootstrap_env()
support.bootstrap_path()

# Live DeepEval must exercise the real MCP tools; only stub for offline tests.
_LIVE_EVAL = os.getenv("RUN_AGENT_EVALS") == "1"
if not _LIVE_EVAL:
    support.install_tools_stub()

import systemonedecition as routing  # noqa: E402


@pytest.fixture
def decide():
    """Run ``decide`` against a synthetic Jev response; silence debug prints."""
    import io
    from contextlib import redirect_stdout

    def _decide(**overrides):
        result = support.make_jev_response(**overrides)
        original = routing.processRequest
        routing.processRequest = lambda **_kwargs: result
        try:
            with redirect_stdout(io.StringIO()):
                return routing.decide("synthetic request", "")
        finally:
            routing.processRequest = original

    return _decide


@pytest.fixture(scope="session")
def live_mode() -> bool:
    return os.getenv("RUN_LIVE_MCP_TESTS") == "1"
