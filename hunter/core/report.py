from typing import List, Dict, Any


def generate(violations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    reports = []

    for v in violations:
        reports.append({
            "title": v["schema"],
            "summary": v.get("rule"),
            "proof": v["input"],
            "impact": v["impact"],
        })

    return reports
