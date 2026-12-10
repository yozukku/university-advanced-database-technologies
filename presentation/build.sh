#!/bin/sh
set -eu
cd "$(dirname "$0")"
PYTHONDONTWRITEBYTECODE=1 python3 tools/gen.py
PYTHONDONTWRITEBYTECODE=1 python3 tools/zapas.py
PYTHONDONTWRITEBYTECODE=1 python3 tools/erd.py
cat src/*.part > index.html
wc -c index.html
