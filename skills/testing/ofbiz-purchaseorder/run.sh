#!/usr/bin/env bash
# OFBiz P2P agents tests — Unix
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python -m unittest discover -s "$DIR/tests" -t "$DIR/tests" -v
