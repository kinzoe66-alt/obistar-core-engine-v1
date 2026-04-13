#!/bin/bash

echo "=== RUNNING SYSTEM TEST (RELATION + THREADS) ==="

rm -f memory/memory.json test_output.txt

inputs=(
  "build api"
  "continue"
  "build worker"
  "continue"
  "continue building api"
  "continue worker"
  "build api"
  "continue building api"
  "what is python"
)

for input in "${inputs[@]}"; do
  echo ""
  echo ">>> INPUT: $input"
  python main.py "$input"
done | tee test_output.txt

echo ""
echo "=== VERIFICATION ==="

echo ""
echo "-- Routing (api vs worker) --"
grep -E "api|worker" test_output.txt || true

echo ""
echo "-- Steps --"
grep "Next step" test_output.txt || true

echo ""
echo "-- Explain --"
grep "Here is" test_output.txt || true

echo ""
echo "-- Thread State --"
cat logs/state.json

echo ""
echo "=== TEST COMPLETE ==="