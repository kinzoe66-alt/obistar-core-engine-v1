from hunter.engine.main import hunter
from hunter.core.report import generate


payloads = [
    {"redirect_uri": "https://app.com%2Fevil", "registered_redirect_uri": "https://app.com", "state": "abc"},
    {"redirect_uri": "https://app.com.evil.com", "registered_redirect_uri": "https://app.com", "state": "abc"},
    {"redirect_uri": " https://app.com ", "registered_redirect_uri": "https://app.com", "state": " "},
]


for i, p in enumerate(payloads):
    print(f"\n=== PAYLOAD {i} ===")
    reports = generate(hunter(p))
    for r in reports:
        print(r)
