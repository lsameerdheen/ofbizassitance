#!/usr/bin/env bash
# Run the OFBiz other-domain agent test suite from the repository root.
set -euo pipefail
cd "$(dirname "$0")/../../.."
py -3 -m pytest skills/testing/ofbiz-other -v "$@"
