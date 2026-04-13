from hunter.core.evaluator import run_all
from hunter.core.recorder import Recorder
from hunter.core.variation import apply_variations
from hunter.core.deviation import map_deviation
from hunter.core.report import generate

from hunter.schemas.redirect_uri import redirect_uri_schema
from hunter.schemas.state import state_schema


SCHEMAS = [
    redirect_uri_schema,
    state_schema,
]


def hunter(request):
    recorder = Recorder()

    normalized = apply_variations(request)
    violations = run_all(SCHEMAS, normalized)
    mapped = map_deviation(violations)

    recorder.record(mapped)
    return recorder.get()


if __name__ == "__main__":
    print("RUNNING")

    test_request = {
        "redirect_uri": "https://evil.com/callback",
        "registered_redirect_uri": "https://app.com/callback",
        "state": "",
    }

    result = hunter(test_request)
    reports = generate(result)

    print("REPORTS:", reports)
