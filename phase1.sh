#!/bin/bash
set -euo pipefail

echo "=== PHASE 1: CORE ==="
python main.py "build api"
python main.py "build worker"
python main.py "continue api"
echo "=== PHASE 1 COMPLETE ==="
