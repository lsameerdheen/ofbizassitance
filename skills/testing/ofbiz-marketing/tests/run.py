"""Pytest runner shim for editors that call ``python run.py``.

The real runner is pytest:
``python -m pytest skills/testing/ofbiz-marketing``.
"""
from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    import pytest

    here = Path(__file__).resolve().parent
    return pytest.main([str(here), "-v", *sys.argv[1:]])


if __name__ == "__main__":
    raise SystemExit(main())
