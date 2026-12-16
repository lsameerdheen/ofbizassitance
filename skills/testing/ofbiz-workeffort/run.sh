#!/usr/bin/env bash
# Run the OFBiz work-effort agent test suite from the repository root.
set -euo pipefail
cd "$(dirname "$0")/../../.."
py -3 -m pytest skills/testing/ofbiz-workeffort -v "$@"
