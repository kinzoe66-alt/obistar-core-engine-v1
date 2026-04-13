from dataclasses import dataclass
from typing import Any, Callable, Dict


@dataclass(frozen=True)
class Schema:
    id: str
    signal: Callable[[Dict[str, Any]], Dict[str, Any]]
    invariant: Callable[[Dict[str, Any]], bool]
    report: Dict[str, str]
