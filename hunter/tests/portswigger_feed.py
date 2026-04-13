from hunter.engine.main import hunter


payloads = [
    {"redirect_uri": "https://app.com%2Fevil", "registered_redirect_uri": "https://app.com", "state": "abc"},
    {"redirect_uri": " https://app.com ", "registered_redirect_uri": "https://app.com", "state": " "},
    {"redirect_uri": "https://app.com.evil.com", "registered_redirect_uri": "https://app.com", "state": "abc"},
]


for i, p in enumerate(payloads):
    result = hunter(p)
    print(f"\nCASE {i}")
    print("INPUT:", p)
    print("OUTPUT:", result)
