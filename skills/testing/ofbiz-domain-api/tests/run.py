"""Run the offline domain API suite with pytest."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def main() -> int:
    raise SystemExit(pytest.main([str(HERE), "-q"]))


if __name__ == "__main__":
    sys.exit(main())
