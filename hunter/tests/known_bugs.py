from hunter.engine.main import hunter
from hunter.core.report import generate


known_bugs = [
    # Redirect URI real patterns
    {
        "name": "prefix_bypass_real",
        "input": {
            "redirect_uri": "https://app.com.evil.com",
            "registered_redirect_uri": "https://app.com",
            "state": "abc"
        }
    },
    {
        "name": "encoded_bypass_real",
        "input": {
            "redirect_uri": "https://app.com%2Fevil",
            "registered_redirect_uri": "https://app.com",
            "state": "abc"
        }
    },

    # State bugs
    {
        "name": "missing_state_real",
        "input": {
            "redirect_uri": "https://app.com",
            "registered_redirect_uri": "https://app.com"
        }
    },
    {
        "name": "empty_state_real",
        "input": {
            "redirect_uri": "https://app.com",
            "registered_redirect_uri": "https://app.com",
            "state": ""
        }
    }
]


for bug in known_bugs:
    print(f"\n=== {bug['name']} ===")

    violations = hunter(bug["input"])
    reports = generate(violations)

    for r in reports:
        print(r)
