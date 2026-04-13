from hunter.engine.main import hunter


def run(name, request):
    result = hunter(request)
    print(f"\n{name}")
    print("Input:", request)
    print("Violations:", result)


def main():
    tests = [
        # Redirect URI variations
        ("subdomain_bypass", {
            "redirect_uri": "https://evil.app.com",
            "registered_redirect_uri": "https://app.com",
            "state": "abc",
        }),
        ("prefix_bypass", {
            "redirect_uri": "https://app.com.evil.com",
            "registered_redirect_uri": "https://app.com",
            "state": "abc",
        }),
        ("path_bypass", {
            "redirect_uri": "https://app.com/evil",
            "registered_redirect_uri": "https://app.com",
            "state": "abc",
        }),

        # State variations
        ("missing_state", {
            "redirect_uri": "https://app.com",
            "registered_redirect_uri": "https://app.com",
        }),
        ("null_state", {
            "redirect_uri": "https://app.com",
            "registered_redirect_uri": "https://app.com",
            "state": None,
        }),
        ("empty_state", {
            "redirect_uri": "https://app.com",
            "registered_redirect_uri": "https://app.com",
            "state": "",
        }),

        # Combined adversarial
        ("combined_attack", {
            "redirect_uri": "https://app.com.evil.com",
            "registered_redirect_uri": "https://app.com",
            "state": "",
        }),
    ]

    for name, request in tests:
        run(name, request)


if __name__ == "__main__":
    main()
