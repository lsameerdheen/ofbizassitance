"""Discover and run every OFBiz P2P-agent test with the standard library runner.

Usage (from the repository root):

    py -3 skills/testing/ofbiz-purchaseorder/tests/run.py

No pytest, no plugins: ``unittest`` only.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    sys.path.insert(0, str(HERE))
    suite = unittest.TestLoader().discover(str(HERE), top_level_dir=str(HERE))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
