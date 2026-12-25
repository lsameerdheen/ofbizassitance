"""Pytest path setup for the OFBiz purchase-order unittest suite.

The canonical runner is ``tests/run.py`` (stdlib unittest); this shim also
allows direct pytest invocation from the repository root.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
