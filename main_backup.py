import sys
import re
from urllib.parse import urlparse, unquote

from interaction.steps.interpretation import interpret
from interaction.steps.confidence import evaluate
from interaction.steps.reasoning import reason
from interaction.steps.response_selection import select
from interaction.steps.response_execution import execute


def normalize(uri: str) -> str:
    try:
        return unquote(unquote(uri))
    except Exception:
        return uri


def extract_host(uri: str) -> str:
    try:
        return urlparse(uri).netloc.lower()
    except Exception:
        return ""


def is_malicious_host(host: str) -> bool:
    if not host:
        return False
    if host == "evil.com":
        return True
    if host.endswith(".evil.com"):
        return True
    if "@evil.com" in host:
        return True
    return False


def detect_redirect_issue(r: str) -> dict | None:
    if "redirect_uri=" not in r:
        return None

    raw_uri = r.split("redirect_uri=")[-1].split()[0]
    uri = normalize(raw_uri)
    host = extract_host(uri)

    token_leak = "#access_token" in uri

    if is_malicious_host(host) or token_leak:
        return {
            "vulnerability": "redirect_uri_misvalidation",
            "classification": "open_redirect",
            "is_vulnerable": True,
        }

    return None


def extract_state_value(r: str) -> str | None:
    match = re.search(r"state=([^&\s]*)", r)
    if match:
        return match.group(1)
    return None


def detect_missing_state(r: str) -> dict | None:
    # natural language
    if "without state" in r or "missing state" in r:
        return {
            "vulnerability": "missing_state",
            "classification": "csrf",
            "is_vulnerable": True,
        }

    # real OAuth request
    if "redirect_uri" in r:
        if "state=" not in r:
            return {
                "vulnerability": "missing_state",
                "classification": "csrf",
                "is_vulnerable": True,
            }

        state_value = extract_state_value(r)

        if state_value is None or state_value.strip() == "":
            return {
                "vulnerability": "missing_state",
                "classification": "csrf",
                "is_vulnerable": True,
            }

    return None


def extract_structured(response: str) -> dict:
    r = response.lower()

    redirect_issue = detect_redirect_issue(r)
    if redirect_issue:
        return redirect_issue

    state_issue = detect_missing_state(r)
    if state_issue:
        return state_issue

    return {
        "vulnerability": None,
        "classification": None,
        "is_vulnerable": False,
    }


def run_system(user_input: str):
    signals = interpret(user_input)
    confidence = evaluate(signals)

    memory = {}

    reasoning_output = reason(user_input, signals, confidence, memory)
    response_type = select(confidence, signals, reasoning_output)

    response = execute(response_type, user_input)

    structured = extract_structured(response)

    return {
        "signals": signals,
        "confidence": confidence,
        "reasoning": reasoning_output,
        "response_type": response_type,
        "response": response,
        "vulnerability": structured["vulnerability"],
        "classification": structured["classification"],
        "is_vulnerable": structured["is_vulnerable"],
    }


def main() -> None:
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
    else:
        user_input = input("> ")

    result = run_system(user_input)

    if isinstance(result, dict):
        print(result.get("response", ""))
    else:
        print(result)


if __name__ == "__main__":
    main()