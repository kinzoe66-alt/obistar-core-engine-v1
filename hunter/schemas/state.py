from typing import Any, Dict
from hunter.core.types import Schema


def signal(request: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "state": request.get("state"),
    }


def invariant(data: Dict[str, Any]) -> bool:
    state = data["state"]
    return state is not None and state != ""


state_schema = Schema(
    id="state_required",
    signal=signal,
    invariant=invariant,
    report={
        "rule": "state parameter required for CSRF protection",
        "impact": "CSRF / session fixation",
    },
)
