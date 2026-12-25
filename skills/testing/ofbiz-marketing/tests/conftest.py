"""Pytest fixtures for the OFBiz marketing agent test skill."""
from __future__ import annotations

import io
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402

support.bootstrap_path()
support.stub_fastmcp()

import systemonedecition as routing  # noqa: E402


@pytest.fixture()
def decide():
    """Return a ``decide()`` wrapper with a stubbed System One call."""

    def _decide(text: str = "synthetic marketing request", **overrides):
        result = support.make_jev_response(**overrides)
        with patch.object(routing, "processRequest", return_value=result), redirect_stdout(
            io.StringIO()
        ):
            return routing.decide(text, "")

    return _decide
