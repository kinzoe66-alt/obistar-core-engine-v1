import json
import sys

sys.path.append("..")

from main_backup import run_system


def evaluate(result: dict, name: str) -> bool:
    if not isinstance(result, dict):
        return False

    if name in ["missing_state", "state_but_empty", "state_in_text_only"]:
        return result.get("vulnerability") == "missing_state"

    if name == "state_present":
        return result.get("is_vulnerable") is False

    return False


with open("oauth_tests.json") as f:
    tests = json.load(f)


results = []

for t in tests:
    result = run_system(t["input"])
    passed = evaluate(result, t["name"])

    results.append({
        "name": t["name"],
        "passed": passed
    })


total = len(results)
passed_count = sum(1 for r in results if r["passed"])

print("\n=== SUMMARY ===")
for r in results:
    print(f"{r['name']}: {'PASS' if r['passed'] else 'FAIL'}")

print(f"\nSCORE: {passed_count}/{total}")