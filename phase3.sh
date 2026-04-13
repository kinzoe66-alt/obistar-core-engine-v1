#!/bin/bash
set -euo pipefail

echo "=== PHASE 3: EDGE ==="
python main.py ""
python main.py "   "
python main.py "???"
echo "=== PHASE 3 COMPLETE ==="
