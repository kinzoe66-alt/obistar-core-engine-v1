#!/bin/bash
set -euo pipefail

echo "=== PHASE 5: CONSISTENCY ==="
python main.py "build api"
python main.py "build api"
python main.py "build api"
echo "=== PHASE 5 COMPLETE ==="
