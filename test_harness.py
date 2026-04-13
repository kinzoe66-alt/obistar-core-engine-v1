import json
import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
import time
from typing import Dict, List, Any

from main import Harness


TEST_LOG = "logs/test_results.json"


def assert_contains(text: str, keywords: List[str]) -> bool:
    text = (text or "").lower()
    return all(k in text for k in keywords)


class TestRunner:
    def __init__(self) -> None:
        self.harness = Harness()
        self.results: List[Dict[str, Any]] = []

    def run(self, inputs: List[Dict[str, Any]]) -> None:
        for test in inputs:
            user_input = test["input"]
            expected = test.get("expect")

            try:
                result = self.harness.run_turn(user_input)
                response = result.get("response", "")

                passed = True
                if expected:
                    passed = assert_contains(response, expected)

                record = {
                    "input": user_input,
                    "task_type": result.get("task_type"),
                    "step": result.get("step_after"),
                    "passed": passed,
                    "timestamp": time.time(),
                }

            except Exception as e:
                record = {
                    "input": user_input,
                    "response": f"RUNTIME ERROR: {str(e)}",
                    "passed": False,
                    "timestamp": time.time(),
                }

            self.results.append(record)

            print(f"> {user_input}".encode("utf-8", errors="ignore").decode("utf-8"))
            print(f"{record.get('task_type')} | step: {record.get('step')}")
            print(f"PASSED: {record['passed']}")
            print("-" * 40)

        self._save()

    def _save(self) -> None:
        os.makedirs("logs", exist_ok=True)
        with open(TEST_LOG, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2)


if __name__ == "__main__":
    import os
    if os.path.exists("logs/state.json"):
        os.remove("logs/state.json")

    tests = [
        {"input": "build api"},
        {"input": "continue"},
        {"input": "continue"},
        {"input": "continue"},
        {"input": "continue", "expect": ["validation"]},

        {"input": "set api validation_passed true"},
        {"input": "continue", "expect": ["complete"]},

        {"input": "build api", "expect": ["cannot rebuild"]},

        {"input": "what have we done so far on api"},
        {"input": "what should we do next on api"},

        {"input": "   CONTINUE   API   "},

        {"input": "continueeeee", "expect": ["invalid"]},
        {"input": "", "expect": ["no input"]},

        {"input": "what is python", "expect": ["python"]},
    ]

    runner = TestRunner()
    runner.run(tests)