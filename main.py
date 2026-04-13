import json
import os
import re
import sys
import time
from typing import Any, Dict, Optional, List

from main_backup import run_system


LOG_PATH = "logs/harness.log"
STATE_PATH = "logs/state.json"


WORKFLOW_STEPS = [
    "initialize",
    "design",
    "implement",
    "validate",
    "complete",
]


STEP_RULES = {
    "validate": {
        "requires": "validation_passed",
        "message": "Validation required before completion.",
    }
}


DIRECT_COMMAND_PATTERNS = (
    re.compile(r"^build\s+[a-zA-Z0-9_\-]+$", re.IGNORECASE),
    re.compile(r"^continue$", re.IGNORECASE),
    re.compile(r"^continue\s+[a-zA-Z0-9_\-]+$", re.IGNORECASE),
    re.compile(r"^what\s+have\s+we\s+done\s+so\s+far\s+on\s+[a-zA-Z0-9_\-]+$", re.IGNORECASE),
    re.compile(r"^what\s+should\s+we\s+do\s+next\s+on\s+[a-zA-Z0-9_\-]+$", re.IGNORECASE),
    re.compile(r"^set\s+[a-zA-Z0-9_\-]+\s+[a-zA-Z0-9_\-]+\s+(true|false)$", re.IGNORECASE),
)


def is_direct_command(user_input: str) -> bool:
    normalized = re.sub(r"\s+", " ", user_input.strip().lower())
    return any(p.fullmatch(normalized) for p in DIRECT_COMMAND_PATTERNS)


class StateStore:
    def __init__(self, path: str = STATE_PATH) -> None:
        self.path = path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.state = self._load()

    def _load(self) -> Dict[str, Any]:
        if not os.path.exists(self.path):
            return {"objects": {}, "last_object": None}
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"objects": {}, "last_object": None}

    def save(self) -> None:
        temp_path = self.path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f)
        os.replace(temp_path, self.path)

    def get_object(self, name: str) -> Dict[str, Any]:
        if name not in self.state["objects"]:
            self.state["objects"][name] = {
                "step_index": 0,
                "history": [],
                "flags": {},
            }
        return self.state["objects"][name]

    def get_step(self, name: str) -> str:
        return WORKFLOW_STEPS[self.get_object(name)["step_index"]]

    def get_history(self, name: str) -> List[Dict[str, Any]]:
        return self.get_object(name)["history"]

    def update(self, command: Optional[str], result: Dict[str, Any]) -> None:
        if not command or not command.startswith(("build", "continue")):
            return

        obj = self._extract_object(command)
        if not obj:
            return

        obj_state = self.get_object(obj)

        if command.startswith("build"):
            obj_state["step_index"] = 0

        elif command.startswith("continue"):
            current_step = WORKFLOW_STEPS[obj_state["step_index"]]
            rule = STEP_RULES.get(current_step)

            if rule and not obj_state["flags"].get(rule["requires"]):
                obj_state["history"].append(
                    {
                        "command": command,
                        "result": result,
                        "step": current_step,
                        "timestamp": time.time(),
                    }
                )
                self.state["last_object"] = obj
                self.save()
                return

            if obj_state["step_index"] < len(WORKFLOW_STEPS) - 1:
                obj_state["step_index"] += 1

        obj_state["history"].append(
            {
                "command": command,
                "result": result,
                "step": WORKFLOW_STEPS[obj_state["step_index"]],
                "timestamp": time.time(),
            }
        )

        self.state["last_object"] = obj
        self.save()

    def resolve_continue(self, command: Optional[str]) -> Optional[str]:
        if command is None:
            return None
        if command.strip().lower() == "continue":
            obj = self.state.get("last_object")
            return f"continue {obj}" if obj else None
        return command

    def normalize_command(self, command: Optional[str]) -> Optional[str]:
        if command is None:
            return None
        command = command.strip().lower()
        if command.startswith("continue building "):
            obj = command.replace("continue building ", "", 1).strip()
            return f"continue {obj}"
        return command

    def validate(self, command: Optional[str]) -> Optional[str]:
        if command is None:
            return None

        obj = self._extract_object(command)
        obj_state = self.state["objects"].get(obj) if obj else None

        if command.startswith("continue"):
            if not obj or not obj_state:
                return None
            if obj_state["step_index"] >= len(WORKFLOW_STEPS) - 1:
                return "INVALID_COMPLETE"

        if command.startswith("build"):
            if obj and obj_state and obj_state["step_index"] > 0:
                return "INVALID_REBUILD"

        return command

    @staticmethod
    def _extract_object(command: str) -> Optional[str]:
        command = command.strip().lower()
        if command.startswith("continue building "):
            return command.replace("continue building ", "", 1).strip()
        if command.startswith("continue "):
            return command.replace("continue ", "", 1).strip()
        if command.startswith("build "):
            return command.replace("build ", "", 1).strip()
        return None


class Gateway:
    @staticmethod
    def execute(command: Optional[str]) -> Dict[str, Any]:
        if command == "INVALID_COMPLETE":
            return {
                "response": "Already complete. No further steps.",
                "task_type": "GUARD",
                "timestamp": time.time(),
            }

        if command == "INVALID_REBUILD":
            return {
                "response": "Cannot rebuild while in progress.",
                "task_type": "GUARD",
                "timestamp": time.time(),
            }

        if command is None:
            return {
                "response": "Invalid request.",
                "task_type": "INVALID",
                "timestamp": time.time(),
            }

        cmd = command.strip().lower()

        if cmd.startswith("build "):
            obj = cmd.split()[1]
            return {
                "response": f"Starting system build for: {obj}",
                "task_type": "BUILD",
                "object": obj,
                "timestamp": time.time(),
            }

        if cmd.startswith("continue "):
            obj = cmd.split()[1]
            return {
                "response": f"Continuing work on: {obj}",
                "task_type": "CONTINUE",
                "object": obj,
                "timestamp": time.time(),
            }

        return {
            "response": "Invalid request.",
            "task_type": "INVALID",
            "timestamp": time.time(),
        }


class HarnessLogger:
    def __init__(self, path: str = LOG_PATH) -> None:
        self.path = path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

    def log(self, record: Dict[str, Any]) -> None:
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")


class Harness:
    def __init__(self) -> None:
        self.logger = HarnessLogger()
        self.state = StateStore()

    def _handle_query(self, command: Optional[str]) -> Optional[Dict[str, Any]]:
        if not isinstance(command, str):
            return None

        cmd = re.sub(r"\s+", " ", command.strip().lower())

        if cmd.startswith("what have we done so far on "):
            obj = cmd.replace("what have we done so far on ", "", 1).strip()
            history = self.state.get_history(obj)
            if not history:
                return {"response": f"No work has been done on {obj}."}
            steps = [h["step"] for h in history]
            return {"response": f"{obj} progress: " + " → ".join(steps)}

        if cmd.startswith("what should we do next on "):
            obj = cmd.replace("what should we do next on ", "", 1).strip()
            if obj not in self.state.state["objects"]:
                return {"response": f"{obj} is not defined."}
            step = self.state.get_step(obj)
            return {"response": f"Next step for {obj}: {step}"}

        return None

    def run_turn(self, user_input: str) -> Dict[str, Any]:
        if not user_input or not user_input.strip():
            return {"response": "No input provided."}

        if not is_direct_command(user_input):
            normalized = user_input.strip().lower()

            if normalized.startswith("continue") or normalized.startswith("build"):
                return {"response": "Invalid request."}

            if not re.match(r"^[a-zA-Z0-9_\-]+( [a-zA-Z0-9_\-]+)*$", normalized):
                return {"response": "Invalid request."}

            return run_system(user_input)

        command = user_input.strip()

        if command.lower().startswith("set "):
            parts = command.split()
            _, obj, key, value = parts
            obj_state = self.state.get_object(obj)
            obj_state.setdefault("flags", {})[key] = value.lower() == "true"
            self.state.save()
            return {"response": f"{key} set for {obj}"}

        query_result = self._handle_query(command)
        if query_result:
            return query_result

        command = self.state.resolve_continue(command)
        command = self.state.normalize_command(command)
        command = self.state.validate(command)

        obj = self.state._extract_object(command) if isinstance(command, str) else None
        step_before = self.state.get_step(obj) if obj else None

        if isinstance(command, str) and command.startswith("continue") and obj:
            gate_state = self.state.get_object(obj)
            current_step = WORKFLOW_STEPS[gate_state["step_index"]]
            rule = STEP_RULES.get(current_step)

            if rule and not gate_state["flags"].get(rule["requires"]):
                blocked = {
                    "response": rule["message"],
                    "task_type": "BLOCKED",
                    "timestamp": time.time(),
                }
                self.state.update(command, blocked)
                return blocked

        result = Gateway.execute(command)
        self.state.update(command, result)

        step_after = self.state.get_step(obj) if obj else None

        if obj and isinstance(command, str) and command.startswith(("build", "continue")):
            result["response"] = f"{result.get('response')} | Next step: {step_after}"

        record = {
            "input": user_input,
            "command": command,
            "result": result,
            "step_before": step_before,
            "step_after": step_after,
        }

        self.logger.log(record)

        result["task_type"] = result.get("task_type", "SYSTEM")
        result["step_after"] = step_after
        return result


def main() -> None:
    if len(sys.argv) <= 1 or not " ".join(sys.argv[1:]).strip():
        print("No input provided.")
        return

    harness = Harness()
    result = harness.run_turn(" ".join(sys.argv[1:]))

    print(result.get("response", ""))


if __name__ == "__main__":
    main()