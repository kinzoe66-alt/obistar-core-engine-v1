from typing import Any, Dict, List
from hunter.core.types import Schema


def evaluate(schema: Schema, request: Dict[str, Any]) -> Dict[str, Any] | None:
    data = schema.signal(request)

    if not schema.invariant(data):
        return {
            "schema": schema.id,
            "input": data,
            "impact": schema.report["impact"],
            "rule": schema.report["rule"],
            "position": "request",  # fixed for now
        }

    return None


def run_all(schemas: List[Schema], request: Dict[str, Any]) -> List[Dict[str, Any]]:
    results = []

    for schema in schemas:
        violation = evaluate(schema, request)
        if violation:
            results.append(violation)

    return results
