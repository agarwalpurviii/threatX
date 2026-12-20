"""Coordinate threat assessment through direct Python calls."""

from llm.analysis import assess
from qml.predict import predict
from verification.verifier import verify


def run_pipeline(input_type: str, data: dict) -> dict:
    """Return the documented report for normalized input."""
    qml_result = predict(input_type, data)
    llm_result = assess(input_type, data)
    verification_result = verify(qml_result, llm_result)

    threat_type = "unknown"
    if (
        qml_result["status"] == llm_result["status"] == verification_result["status"] == "ok"
        and verification_result["agreement"] is True
        and qml_result["predicted_label"] == llm_result["predicted_label"]
    ):
        threat_type = qml_result["predicted_label"] or "unknown"

    return {
        "input_type": input_type,
        "threat_type": threat_type,
        "risk_level": verification_result["risk_level"],
        "qml_result": qml_result,
        "llm_result": llm_result,
        "verification_result": verification_result,
        "recommendations": [],
        "is_mock": False,
    }
