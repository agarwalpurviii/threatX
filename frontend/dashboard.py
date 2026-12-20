"""Display a THREATX threat report."""

import streamlit as st


def show_report(report: dict) -> None:
    """Show the overall outcome and the status of each analysis stage."""
    st.subheader("Threat report")
    if report["is_mock"]:
        st.info("Sample report for demonstration.")

    risk, threat = st.columns(2)
    risk.metric("Risk", report["risk_level"].capitalize())
    threat.metric("Threat type", report["threat_type"].replace("_", " ").capitalize())

    for label, field in (
        ("QML", "qml_result"),
        ("Gemini", "llm_result"),
        ("Verification", "verification_result"),
    ):
        result = report[field]
        with st.expander(f"{label} · {result['status'].capitalize()}"):
            if result.get("predicted_label"):
                st.text(result["predicted_label"])
            if result.get("explanation"):
                st.text(result["explanation"])
            for item in result["limitations"]:
                st.text(item)

    if report["recommendations"]:
        st.subheader("Recommendations")
        for recommendation in report["recommendations"]:
            st.text(recommendation)
