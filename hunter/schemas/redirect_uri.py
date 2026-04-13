from typing import Any, Dict
from hunter.core.types import Schema


def signal(request: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "request_redirect_uri": request.get("redirect_uri"),
        "registered_redirect_uri": request.get("registered_redirect_uri"),
    }


def invariant(data: Dict[str, Any]) -> bool:
    return data["request_redirect_uri"] == data["registered_redirect_uri"]


redirect_uri_schema = Schema(
    id="redirect_uri_match",
    signal=signal,
    invariant=invariant,
    report={
        "rule": "redirect_uri must exactly match registered value",
        "impact": "authorization code leakage / account takeover",
    },
)
