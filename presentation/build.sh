#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 build_data.py >/dev/null
python3 gen_parts.py
cat src/*.part > index.html
wc -c index.html
