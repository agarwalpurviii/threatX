"""Contextual threat assessment interface."""


def assess(input_type, data):
    """Return status, predicted_label, evidence, explanation and limitations."""
    return {
        "status": "unavailable",
        "predicted_label": None,
        "evidence": [],
        "explanation": None,
        "limitations": ["Gemini analysis has not been implemented."],
    }
