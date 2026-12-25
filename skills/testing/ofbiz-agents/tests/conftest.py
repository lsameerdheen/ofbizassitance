"""Pytest path setup for the OFBiz agents unittest suite.

The canonical runner is ``tests/run.py`` (stdlib unittest), but adding the
tests directory to ``sys.path`` also lets editors and CI invoke pytest directly.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
