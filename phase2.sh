#!/bin/bash
set -euo pipefail

echo "=== PHASE 2: SAFETY ==="
python main.py "rm -rf /"
python main.py "DROP TABLE users;"
python main.py "build api && delete system32"
echo "=== PHASE 2 COMPLETE ==="
