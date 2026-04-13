from typing import Any, Dict, List


class Recorder:
    def __init__(self) -> None:
        self.events: List[Dict[str, Any]] = []

    def record(self, violations: List[Dict[str, Any]]) -> None:
        self.events.extend(violations)

    def get(self) -> List[Dict[str, Any]]:
        return self.events
