#!/usr/bin/env bash
# Run the OFBiz accounting agent test skill.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$root"
py -3 -m pytest skills/testing/ofbiz-accounting -v "$@"
