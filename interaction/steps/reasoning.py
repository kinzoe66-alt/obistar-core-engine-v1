from interaction.steps.classification import classify


def reason(user_input, signals, confidence, memory):
    task_type = classify(user_input)
    text = user_input.lower()

    # direct commands override everything
    if text.startswith("build") or text.startswith("continue"):
        return {"situation": "VALID_ACTION", "task_type": task_type}

    if text.startswith("what"):
        return {"situation": "VALID_ACTION", "task_type": task_type}

    if signals.get("correction_signal"):
        return {"situation": "CORRECTION", "task_type": task_type}

    if signals.get("alignment") == "low" and signals.get("intent_strength") == "high":
        return {"situation": "INVALID", "task_type": task_type}

    if signals.get("clarity") == "low":
        return {"situation": "UNCLEAR", "task_type": task_type}

    return {"situation": "VALID_ACTION", "task_type": task_type}