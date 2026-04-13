from typing import Dict, Any
import urllib.parse


def apply_variations(request: Dict[str, Any]) -> Dict[str, Any]:
    mutated = dict(request)

    # redirect_uri normalization + decoding
    if "redirect_uri" in mutated and isinstance(mutated["redirect_uri"], str):
        uri = mutated["redirect_uri"].strip()

        # decode URL encoding
        uri = urllib.parse.unquote(uri)

        # normalize trailing slash
        if uri.endswith("/"):
            uri = uri[:-1]

        mutated["redirect_uri"] = uri

    # state normalization
    if "state" in mutated:
        state = mutated["state"]

        if isinstance(state, str):
            state = state.strip()

            # decode encoding
            state = urllib.parse.unquote(state)

        mutated["state"] = state

    return mutated
