#!/bin/sh
cd "$(dirname "$0")"
echo "=== FlowOS swarm cycle ==="
python3 demo.py
echo
echo "=== Grounded Q&A over the FlowOS book ==="
python3 demo_library.py
echo
echo "=== Tests ==="
python3 -m unittest discover -s tests
