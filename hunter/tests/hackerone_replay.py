from hunter.engine.main import hunter


cases = [
    {
        "name": "real_redirect_uri_leak",
        "input": {
            "redirect_uri": "https://evil.com/callback",
            "registered_redirect_uri": "https://app.com/callback",
            "state": "secure123",
        },
        "expected": "redirect_uri_match",
    },
    {
        "name": "csrf_missing_state",
        "input": {
            "redirect_uri": "https://app.com/callback",
            "registered_redirect_uri": "https://app.com/callback",
            "state": "",
        },
        "expected": "state_required",
    },
]


for case in cases:
    result = hunter(case["input"])
    schemas = [v["schema"] for v in result]

    print(f"\n{case['name']}")
    print("Expected:", case["expected"])
    print("Detected:", schemas)
