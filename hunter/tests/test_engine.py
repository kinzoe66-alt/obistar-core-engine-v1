from hunter.engine.main import hunter


def run_test(name, request, expected_count):
    result = hunter(request)
    actual_count = len(result)

    if actual_count != expected_count:
        print(f"[FAIL] {name}")
        print(f"Expected: {expected_count}, Got: {actual_count}")
        print(f"Result: {result}")
        return False

    print(f"[PASS] {name}")
    return True


def main():
    tests = [
        (
            "valid_request",
            {
                "redirect_uri": "https://app.com/callback",
                "registered_redirect_uri": "https://app.com/callback",
                "state": "abc",
            },
            0,
        ),
        (
            "redirect_uri_mismatch",
            {
                "redirect_uri": "https://evil.com",
                "registered_redirect_uri": "https://app.com",
                "state": "abc",
            },
            1,
        ),
        (
            "missing_state",
            {
                "redirect_uri": "https://app.com",
                "registered_redirect_uri": "https://app.com",
                "state": "",
            },
            1,
        ),
        (
            "both_violations",
            {
                "redirect_uri": "https://evil.com",
                "registered_redirect_uri": "https://app.com",
                "state": "",
            },
            2,
        ),
    ]

    failures = 0

    for name, request, expected in tests:
        if not run_test(name, request, expected):
            failures += 1

    if failures == 0:
        print("\nALL TESTS PASSED")
    else:
        print(f"\nFAILURES: {failures}")


if __name__ == "__main__":
    main()
