"""Evidence-based explanation interfaces."""


def explain(supported_evidence):
    """Summarize supported evidence, with model-level explanations planned."""
    if not supported_evidence:
        return "No evidence has been verified."
    raise NotImplementedError("Evidence summaries are pending.")
