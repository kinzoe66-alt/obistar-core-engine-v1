from typing import Dict, Any, List


def map_deviation(violations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    mapped = []

    for v in violations:
        mapped.append({
            "schema": v["schema"],
            "deviation": "spec_violation",
            "input": v["input"],
            "impact": v["impact"],
            "position": v.get("position"),
            "rule": v.get("rule"),
        })

    return mapped
