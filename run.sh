#!/bin/sh
# Reproduce Erdos #294 exact table. Requires: pip install ortools highspy
set -e
cd "$(dirname "$0")"
nice -n 10 python3 verify294.py
nice -n 10 python3 alt294.py
mkdir -p rerun && cp solver294.py rerun/
cd rerun && nice -n 10 python3 solver294.py 2 17
