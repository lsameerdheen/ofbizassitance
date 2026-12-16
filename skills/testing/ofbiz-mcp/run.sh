#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")"
py -3 tests/run.py
