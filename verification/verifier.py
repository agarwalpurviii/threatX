"""Evidence checks, prediction comparison and risk scoring interface."""

from verification.explainability import explain


def verify(qml_result, llm_result):
    """Return verification status, risk, agreement, evidence and limitations.

    Future implementations should validate evidence, compare predictions, look
    for contradictions and justify high, low or uncertain risk.
    """
    supported_evidence = []
    return {
        "status": "unavailable",
        "risk_level": "uncertain",
        "agreement": None,
        "supported_evidence": supported_evidence,
        "explanation": explain(supported_evidence),
        "limitations": ["Prediction comparison and evidence checks are pending."],
    }
