#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/../../../ofbiz-agent-frontend"
# node_modules may exist with only the app deps; the test stack needs vitest.
[ -d node_modules/vitest ] || npm install
npm test
