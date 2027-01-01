
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
from collections import Counter
import json
import io
import re
import uuid
import html

import pandas as pd
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="THREATX | Cyber Threat Analysis",
    page_icon="T",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# 2. CSS STYLING
# ============================================================

def load_css():

    css_file = Path(__file__).parent / "styles.css"

    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as file:
            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )

    st.markdown(
        """
        <style>

        [data-testid="stSidebar"] {
            display: none !important;
        }

        [data-testid="collapsedControl"] {
            display: none !important;
        }

        .block-container {
            max-width: 1320px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .threatx-eyebrow {
            color: #648473;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.13em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }

        .threatx-subtitle {
            color: #737B76;
            font-size: 0.96rem;
            line-height: 1.6;
            margin-top: -0.5rem;
        }

        .dashboard-intro {
            color: #58635D;
            font-size: 0.95rem;
            line-height: 1.75;
            max-width: 900px;
        }

        .system-badge {
            display: inline-block;
            background: #E8F0E9;
            color: #405F53;
            border: 1px solid #D5E2D7;
            border-radius: 20px;
            padding: 7px 13px;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-align: center;
        }

        .nav-card-title {
            color: #263F35;
            font-size: 1.02rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            letter-spacing: 0.02em;
        }

        .nav-card-description {
            color: #737B76;
            font-size: 0.87rem;
            line-height: 1.65;
            min-height: 3.5rem;
        }

        .section-description {
            color: #737B76;
            font-size: 0.88rem;
            line-height: 1.6;
            margin-top: -0.4rem;
        }

        .architecture-step {
            background: #F4F7F4;
            border: 1px solid #E0E7E0;
            border-radius: 10px;
            padding: 17px 12px;
            text-align: center;
            min-height: 115px;
        }

        .architecture-step-title {
            color: #263F35;
            font-size: 0.86rem;
            font-weight: 700;
            margin-bottom: 7px;
        }

        .architecture-step-description {
            color: #737B76;
            font-size: 0.77rem;
            line-height: 1.5;
        }

        .architecture-number {
            color: #648473;
            font-size: 0.73rem;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .status-active {
            color: #34724E;
            background: #E8F3EB;
            border: 1px solid #D2E6D7;
            padding: 4px 9px;
            border-radius: 12px;
            font-size: 0.73rem;
            font-weight: 700;
        }

        .status-pending {
            color: #896A36;
            background: #F8F2E7;
            border: 1px solid #EBDFC5;
            padding: 4px 9px;
            border-radius: 12px;
            font-size: 0.73rem;
            font-weight: 700;
        }

        .status-unavailable {
            color: #8B5555;
            background: #F8EEEE;
            border: 1px solid #EBDADA;
            padding: 4px 9px;
            border-radius: 12px;
            font-size: 0.73rem;
            font-weight: 700;
        }

        .report-heading {
            color: #263F35;
            font-size: 1rem;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .muted-text {
            color: #737B76;
            font-size: 0.85rem;
            line-height: 1.6;
        }

        .pipeline-card {
            background: #F7F9F7;
            border: 1px solid #E1E8E1;
            border-radius: 11px;
            padding: 17px;
            min-height: 145px;
        }

        .pipeline-title {
            color: #263F35;
            font-size: 0.94rem;
            font-weight: 700;
            margin-bottom: 9px;
        }

        .pipeline-description {
            color: #737B76;
            font-size: 0.82rem;
            line-height: 1.55;
            margin-top: 9px;
        }

        .workflow-label {
            color: #648473;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.1em;
        }

        .risk-panel {
            background: #F7F9F7;
            border: 1px solid #E1E8E1;
            border-radius: 11px;
            padding: 18px;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF;
            border-color: #E1E5DF !important;
            border-radius: 11px !important;
        }

        div[data-testid="stMetric"] {
            background: #F7F9F7;
            border: 1px solid #E4E9E3;
            border-radius: 10px;
            padding: 15px;
        }

        .stButton > button {
            border-radius: 8px;
            font-weight: 600;
            min-height: 40px;
        }

        .stDownloadButton > button {
            border-radius: 8px;
            font-weight: 600;
        }

        div[data-testid="stFileUploader"] {
            border-radius: 10px;
        }

        h1, h2, h3 {
            color: #263F35;
        }

        hr {
            border-color: #E1E7E1;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


load_css()


# ============================================================
# 3. SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "page": "DASHBOARD",
    "scan_history": [],
    "analysis_result": None,
    "selected_scan_id": None,
    "pending_request": None,
    "component_status": {},
    "column_mapping": {}
}

for key, value in DEFAULT_STATE.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 4. NAVIGATION
# ============================================================

def navigate_to(page_name):

    st.session_state.page = page_name
    st.rerun()


def show_back_to_dashboard():

    if st.button(
        "BACK TO DASHBOARD",
        key=f"back_{st.session_state.page}"
    ):
        navigate_to("DASHBOARD")

    st.write("")


def show_page_header(eyebrow, title, description=""):

    st.markdown(
        f'<div class="threatx-eyebrow">{eyebrow}</div>',
        unsafe_allow_html=True
    )

    st.title(title.upper())

    if description:

        st.markdown(
            f'<div class="threatx-subtitle">'
            f'{description}</div>',
            unsafe_allow_html=True
        )


def section_description(description):

    st.markdown(
        f'<div class="section-description">'
        f'{description}</div>',
        unsafe_allow_html=True
    )


# ============================================================
# 5. GENERAL HELPERS
# ============================================================

def safe_text(value):

    if value is None:
        return "UNAVAILABLE"

    if isinstance(value, (dict, list)):
        return json.dumps(value, indent=2, default=str)

    return str(value)


def get_result_value(result, keys, default=None):

    if not isinstance(result, dict):
        return default

    for key in keys:

        if key in result and result[key] is not None:
            return result[key]

    return default


def format_date():

    return datetime.now().strftime("%d-%m-%Y %H:%M")


def validate_url(url):

    cleaned = url.strip()

    if not cleaned:
        return False, "PLEASE ENTER A URL."

    try:
        parsed = urlparse(cleaned)

        if parsed.scheme.lower() not in ("http", "https"):
            return False, "URL MUST BEGIN WITH HTTP:// OR HTTPS://."

        if not parsed.hostname:
            return False, "PLEASE ENTER A VALID URL."

        if any(char.isspace() for char in cleaned):
            return False, "URL MUST NOT CONTAIN SPACES."

        return True, cleaned

    except Exception:
        return False, "UNABLE TO VALIDATE THIS URL."


def get_scan_status(result):

    if not isinstance(result, dict):
        return "UNAVAILABLE"

    status = str(result.get("status", "")).upper()

    if status in {"COMPLETED", "SUCCESS", "SUCCESSFUL"}:
        return "COMPLETED"

    if status in {"PROCESSING", "PENDING"}:
        return status

    if status in {"FAILED", "ERROR"}:
        return "FAILED"

    risk = get_result_value(result, ["risk_score", "risk"])

    threat = get_result_value(
        result,
        ["threat_type", "threat_level", "classification"]
    )

    if risk is not None or (
        threat is not None
        and str(threat).upper() not in {
            "UNAVAILABLE", "UNKNOWN", "PENDING"
        }
    ):
        return "COMPLETED"

    return "UNAVAILABLE"


def get_result_summary(result):

    if not isinstance(result, dict):
        return "Analysis result is unavailable."

    return safe_text(
        get_result_value(
            result,
            ["ai_explanation", "explanation", "summary"],
            "No explanation was returned by the analysis pipeline."
        )
    )


def get_risk_category(result):

    """
    Uses the backend's supplied risk category when available.
    If only a numerical risk score is supplied, uses display
    thresholds for frontend visualisation.
    """

    supplied_category = get_result_value(
        result,
        ["risk_level", "risk_category"]
    )

    if supplied_category is not None:

        category = str(supplied_category).upper()

        aliases = {
            "CRITICAL": "HIGH",
            "SEVERE": "HIGH",
            "MEDIUM": "MEDIUM",
            "MODERATE": "MEDIUM",
            "LOW": "LOW",
            "HIGH": "HIGH",
            "UNCERTAIN": "UNCERTAIN",
            "UNKNOWN": "UNCERTAIN"
        }

        return aliases.get(category, "UNCERTAIN")

    score = get_result_value(
        result,
        ["risk_score", "risk"]
    )

    if not isinstance(score, (int, float)):
        return "UNCERTAIN"

    if score < 0 or score > 100:
        return "UNCERTAIN"

    if score >= 70:
        return "HIGH"

    if score >= 40:
        return "MEDIUM"

    return "LOW"


def get_recommendations(result):

    recommendations = get_result_value(
        result,
        ["recommendations", "recommended_actions", "mitigations"],
        []
    )

    if isinstance(recommendations, str):
        return [recommendations]

    if isinstance(recommendations, list):
        return recommendations

    if isinstance(recommendations, dict):
        return [
            f"{key}: {value}"
            for key, value in recommendations.items()
        ]

    return []


def get_indicators(result):

    indicators = get_result_value(
        result,
        ["detected_indicators", "indicators"],
        []
    )

    if isinstance(indicators, list):
        return indicators

    if isinstance(indicators, dict):
        return [
            f"{key}: {value}"
            for key, value in indicators.items()
        ]

    if isinstance(indicators, str) and indicators:
        return [indicators]

    return []


def show_status_badge(status):

    status = str(status).upper()

    if status in {"ACTIVE", "COMPLETED", "VERIFIED"}:

        css_class = "status-active"

    elif status in {"PENDING", "PROCESSING"}:

        css_class = "status-pending"

    else:

        css_class = "status-unavailable"

    st.markdown(
        f'<span class="{css_class}">{status}</span>',
        unsafe_allow_html=True
    )


# ============================================================
# 6. BACKEND INTEGRATION
# ============================================================

def run_backend_analysis(input_type, input_data):

    """
    Connects the frontend to backend.main.analyze_input().

    Expected interface:
        analyze_input("url", url)
        analyze_input("document", file_bytes)
        analyze_input("login_logs", file_bytes)
    """

    try:

        from backend.main import analyze_input

        result = analyze_input(
            input_type,
            input_data
        )

        if not isinstance(result, dict):

            raise TypeError(
                "Backend must return a dictionary report."
            )

        return result, None

    except ImportError:

        return None, (
            "BACKEND MODULE COULD NOT BE IMPORTED. "
            "CHECK YOUR PROJECT FOLDER STRUCTURE."
        )

    except ValueError as error:

        return None, str(error)

    except Exception as error:

        return None, (
            f"ANALYSIS COULD NOT BE COMPLETED: {str(error)}"
        )


# ============================================================
# 7. SCAN HISTORY
# ============================================================

def record_request(scan_type, input_name, input_type, input_data):

    scan_id = str(uuid.uuid4())[:8].upper()

    request = {
        "scan_id": scan_id,
        "scan_type": scan_type,
        "input": input_name,
        "input_type": input_type,
        "submitted_at": format_date(),
        "status": "PROCESSING",
        "result": None,
        "error": None
    }

    st.session_state.scan_history.insert(0, request)

    st.session_state.selected_scan_id = scan_id
    st.session_state.pending_request = request

    result, error = run_backend_analysis(
        input_type,
        input_data
    )

    if error:

        request["status"] = (
            "UNAVAILABLE"
            if "could not be imported" in error.lower()
            else "FAILED"
        )

        request["error"] = error

        request["result"] = {
            "status": request["status"],
            "risk_score": None,
            "threat_type": "UNKNOWN",
            "error": error
        }

    else:

        request["result"] = result
        request["status"] = get_scan_status(result)

    st.session_state.analysis_result = request["result"]

    st.session_state.pending_request = None

    st.session_state.component_status["BACKEND"] = (
        "ACTIVE" if not error else "UNAVAILABLE"
    )

    return request


def select_scan(scan_id):

    for scan in st.session_state.scan_history:

        if scan["scan_id"] == scan_id:

            st.session_state.selected_scan_id = scan_id
            st.session_state.analysis_result = scan["result"]

            return


def get_selected_scan():

    selected_id = st.session_state.selected_scan_id

    for scan in st.session_state.scan_history:

        if scan["scan_id"] == selected_id:
            return scan

    return None


# ============================================================
# 8. REPORT GENERATION
# ============================================================

def generate_json_report(scan):

    return json.dumps(
        scan,
        indent=4,
        default=str
    )


def generate_text_report(scan):

    result = scan.get("result") or {}

    indicators = get_indicators(result)
    recommendations = get_recommendations(result)

    lines = [
        "THREATX CYBER THREAT ANALYSIS REPORT",
        "=" * 55,
        "",
        f"SCAN ID: {scan.get('scan_id', 'N/A')}",
        f"SCAN TYPE: {scan.get('scan_type', 'N/A')}",
        f"INPUT: {scan.get('input', 'N/A')}",
        f"DATE: {scan.get('submitted_at', 'N/A')}",
        f"STATUS: {scan.get('status', 'N/A')}",
        "",
        "THREAT ASSESSMENT",
        "-" * 35,
        f"ATTACK TYPE: {safe_text(get_result_value(result, ['threat_type', 'threat_level', 'classification']))}",
        f"RISK SCORE: {safe_text(get_result_value(result, ['risk_score', 'risk']))}",
        f"RISK CATEGORY: {get_risk_category(result)}",
        "",
        "AI ANALYSIS",
        "-" * 35,
        get_result_summary(result),
        "",
        "DETECTED INDICATORS",
        "-" * 35
    ]

    if indicators:

        for item in indicators:
            lines.append(f"- {safe_text(item)}")

    else:

        lines.append("No indicator details are available.")

    lines.extend([
        "",
        "VERIFICATION",
        "-" * 35,
        safe_text(result.get("verification", {})),
        "",
        "RECOMMENDATIONS",
        "-" * 35
    ])

    if recommendations:

        for item in recommendations:
            lines.append(f"- {safe_text(item)}")

    else:

        lines.append(
            "No recommendations were returned by the backend."
        )

    lines.extend([
        "",
        "NOTE:",
        "This report reflects the results returned by THREATX.",
        "Unavailable results must not be interpreted as safe."
    ])

    return "\n".join(lines)


def generate_pdf_report(scan):

    try:

        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle
        )
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors

        buffer = io.BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=42,
            leftMargin=42,
            topMargin=42,
            bottomMargin=42
        )

        styles = getSampleStyleSheet()
        story = []

        result = scan.get("result") or {}

        story.append(Paragraph("THREATX", styles["Title"]))

        story.append(
            Paragraph(
                "CYBER THREAT ANALYSIS REPORT",
                styles["Heading2"]
            )
        )

        story.append(Spacer(1, 18))

        metadata = [
            ["SCAN ID", scan.get("scan_id", "N/A")],
            ["SCAN TYPE", scan.get("scan_type", "N/A")],
            ["SUBMITTED INPUT", scan.get("input", "N/A")],
            ["DATE", scan.get("submitted_at", "N/A")],
            ["STATUS", scan.get("status", "N/A")]
        ]

        table = Table(metadata, colWidths=[125, 360])

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8F0E9")),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#263F35")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE4DC")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 8)
            ])
        )

        story.append(table)
        story.append(Spacer(1, 20))

        sections = [
            (
                "THREAT CLASSIFICATION",
                safe_text(
                    get_result_value(
                        result,
                        ["threat_type", "threat_level", "classification"]
                    )
                )
            ),
            (
                "RISK SCORE",
                safe_text(
                    get_result_value(result, ["risk_score", "risk"])
                )
            ),
            (
                "RISK CATEGORY",
                get_risk_category(result)
            ),
            (
                "ANALYSIS SUMMARY",
                get_result_summary(result)
            ),
            (
                "DETECTED INDICATORS",
                safe_text(get_indicators(result))
            ),
            (
                "VERIFICATION RESULTS",
                safe_text(result.get("verification", {}))
            ),
            (
                "RECOMMENDATIONS",
                safe_text(get_recommendations(result))
            )
        ]

        for heading, content in sections:

            story.append(
                Paragraph(heading, styles["Heading3"])
            )

            safe_content = (
                html.escape(str(content))
                .replace("\n", "<br/>")
            )

            story.append(
                Paragraph(
                    safe_content,
                    styles["BodyText"]
                )
            )

            story.append(Spacer(1, 12))

        document.build(story)

        buffer.seek(0)

        return buffer.getvalue()

    except ImportError:

        return None


def show_report_downloads(scan):

    if not scan:
        return

    st.markdown("### DOWNLOAD REPORT")

    st.caption(
        "Export the selected scan report in your preferred format."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.download_button(
            "DOWNLOAD JSON",
            data=generate_json_report(scan),
            file_name=f"THREATX_{scan['scan_id']}.json",
            mime="application/json",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "DOWNLOAD TXT",
            data=generate_text_report(scan),
            file_name=f"THREATX_{scan['scan_id']}.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col3:

        pdf_data = generate_pdf_report(scan)

        if pdf_data:

            st.download_button(
                "DOWNLOAD PDF",
                data=pdf_data,
                file_name=f"THREATX_{scan['scan_id']}.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        else:

            st.button(
                "PDF UNAVAILABLE",
                disabled=True,
                use_container_width=True
            )

            st.caption(
                "Install reportlab to enable PDF exports."
            )


# ============================================================
# 9. DASHBOARD NAVIGATION CARDS
# ============================================================

def show_navigation_card(
    column,
    title,
    description,
    page_name,
    category
):

    with column:

        with st.container(border=True):

            st.markdown(
                f'<div class="threatx-eyebrow">{category}</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="nav-card-title">{title}</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="nav-card-description">'
                f'{description}</div>',
                unsafe_allow_html=True
            )

            st.write("")

            if st.button(
                "OPEN WORKSPACE",
                key=f"open_{page_name}",
                use_container_width=True
            ):

                navigate_to(page_name)


# ============================================================
# 10. PIPELINE STATUS
# ============================================================

def get_pipeline_status():

    backend_status = st.session_state.component_status.get(
        "BACKEND",
        "PENDING"
    )

    if backend_status == "ACTIVE":

        return {
            "QML DETECTION": "PENDING",
            "LLM ANALYSIS": "PENDING",
            "VERIFICATION": "PENDING"
        }

    return {
        "QML DETECTION": "PENDING",
        "LLM ANALYSIS": "PENDING",
        "VERIFICATION": "PENDING"
    }


def show_pipeline_cards():

    st.markdown("## DETECT. VERIFY. DEFEND.")

    section_description(
        "THREATX combines detection, contextual analysis and "
        "evidence-based verification in a unified workflow."
    )

    st.write("")

    statuses = get_pipeline_status()

    descriptions = {
        "QML DETECTION": (
            "Machine learning classification through the "
            "classical and quantum model pipeline."
        ),
        "LLM ANALYSIS": (
            "Contextual analysis and interpretation of "
            "potential cybersecurity indicators."
        ),
        "VERIFICATION": (
            "Evidence checking, contradiction analysis "
            "and explainable final assessment."
        )
    }

    columns = st.columns(3)

    for column, title in zip(
        columns,
        statuses.keys()
    ):

        with column:

            with st.container(border=True):

                st.markdown(
                    f'<div class="pipeline-title">{title}</div>',
                    unsafe_allow_html=True
                )

                show_status_badge(statuses[title])

                st.markdown(
                    f'<div class="pipeline-description">'
                    f'{descriptions[title]}</div>',
                    unsafe_allow_html=True
                )

    st.caption(
        "Pipeline stages are marked pending until their actual "
        "component outputs or integration status are supplied."
    )


# ============================================================
# 11. RESULT METRICS
# ============================================================

def show_result_cards(result):

    risk = get_result_value(
        result,
        ["risk_score", "risk"]
    )

    threat = get_result_value(
        result,
        ["threat_type", "threat_level", "classification"],
        "UNKNOWN"
    )

    confidence = get_result_value(
        result,
        ["confidence", "prediction_confidence"]
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "RISK SCORE",
            f"{risk}/100"
            if isinstance(risk, (int, float))
            else "N/A"
        )

    with col2:

        st.metric(
            "ATTACK TYPE",
            str(threat).upper()
        )

    with col3:

        st.metric(
            "CONFIDENCE",
            f"{confidence}%"
            if isinstance(confidence, (int, float))
            else "N/A"
        )


# ============================================================
# 12. RISK VISUALISATION
# ============================================================

def show_risk_assessment(result):

    risk_score = get_result_value(
        result,
        ["risk_score", "risk"]
    )

    risk_category = get_risk_category(result)

    st.markdown("### RISK LEVEL")

    with st.container(border=True):

        col1, col2 = st.columns([1, 2])

        with col1:

            st.metric(
                "RISK CATEGORY",
                risk_category
            )

        with col2:

            if isinstance(risk_score, (int, float)):

                st.metric(
                    "RISK SCORE",
                    f"{risk_score}/100"
                )

            else:

                st.metric(
                    "RISK SCORE",
                    "UNAVAILABLE"
                )

        if isinstance(risk_score, (int, float)):

            if 0 <= risk_score <= 100:

                st.progress(
                    int(risk_score),
                    text=f"RISK SCORE: {risk_score}/100"
                )

        else:

            st.info(
                "A numerical risk score has not been returned."
            )

        st.markdown("**RISK CATEGORY GUIDE**")

        guide_columns = st.columns(4)

        categories = [
            ("HIGH", "70–100", "High risk"),
            ("MEDIUM", "40–69", "Moderate risk"),
            ("LOW", "0–39", "Lower risk"),
            ("UNCERTAIN", "N/A", "Insufficient information")
        ]

        for column, (name, score_range, description) in zip(
            guide_columns,
            categories
        ):

            with column:

                st.markdown(f"**{name}**")
                st.caption(score_range)
                st.caption(description)

    st.caption(
        "Display thresholds are used only when the backend returns "
        "a numerical score without a risk category. Confirm the "
        "thresholds with the model/backend team before final deployment."
    )


# ============================================================
# 13. MODEL COMPARISON
# ============================================================

def show_model_comparison(result):

    st.markdown("### MODEL COMPARISON")

    section_description(
        "Comparison of classification outputs returned by "
        "the implemented detection approaches."
    )

    model_results = result.get("model_results", {})

    if not isinstance(model_results, dict):
        model_results = {}

    rows = []

    model_aliases = [
        ("CLASSICAL SVM", ["classical_svm", "svm"]),
        ("QUANTUM SVM", ["qsvm", "quantum_svm"]),
        ("HYBRID MODEL", ["hybrid", "hybrid_model"])
    ]

    for display_name, aliases in model_aliases:

        model = {}

        for alias in aliases:

            if isinstance(model_results.get(alias), dict):

                model = model_results[alias]
                break

        prediction = model.get(
            "prediction",
            "UNAVAILABLE"
        )

        confidence = model.get(
            "confidence"
        )

        rows.append({
            "MODEL": display_name,
            "PREDICTION": safe_text(prediction),
            "CONFIDENCE": (
                f"{confidence}%"
                if isinstance(confidence, (int, float))
                else "N/A"
            )
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True
    )

    if not model_results:

        st.info(
            "Model comparison will populate when the SVM, "
            "QSVM and hybrid model outputs are returned by the backend."
        )


# ============================================================
# 14. URL SCANNER
# ============================================================

def show_url_scanner():

    show_back_to_dashboard()

    show_page_header(
        "SCANNING WORKSPACE / URL",
        "URL SCANNER",
        "Submit a website URL for phishing-related security assessment."
    )

    st.divider()

    with st.container(border=True):

        st.markdown("### ENTER WEBSITE URL")

        st.caption(
            "Enter a complete HTTP or HTTPS URL for analysis."
        )

        with st.form("url_scan_form"):

            url = st.text_input(
                "WEBSITE URL",
                placeholder="https://example.com",
                help="Enter the URL you are authorised to inspect."
            )

            submitted = st.form_submit_button(
                "ANALYSE URL",
                type="primary",
                use_container_width=True
            )

        if submitted:

            valid, message = validate_url(url)

            if not valid:

                st.error(message)

            else:

                st.markdown("#### SUBMITTED URL")
                st.code(message)

                with st.spinner("SUBMITTING URL FOR ANALYSIS..."):

                    scan = record_request(
                        "URL SCAN",
                        message,
                        "url",
                        message
                    )

                if scan["status"] == "COMPLETED":

                    st.success("ANALYSIS COMPLETED.")

                elif scan["status"] == "UNAVAILABLE":

                    st.warning(
                        "INPUT ACCEPTED. ANALYSIS IS CURRENTLY UNAVAILABLE."
                    )

                else:

                    st.error(
                        scan.get("error", "ANALYSIS FAILED.")
                    )

                st.info(f"SCAN ID: {scan['scan_id']}")

                if st.button(
                    "VIEW ANALYSIS REPORT",
                    key="url_view_report"
                ):

                    navigate_to("THREAT_ANALYSIS")


# ============================================================
# 15. DOCUMENT SCANNER
# ============================================================

def extract_document_text(uploaded_file):

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name.lower()

    if filename.endswith(".txt"):

        return file_bytes.decode(
            "utf-8",
            errors="replace"
        )

    if filename.endswith(".pdf"):

        try:

            import fitz

            document = fitz.open(
                stream=file_bytes,
                filetype="pdf"
            )

            pages = []

            for page in document:
                pages.append(page.get_text())

            document.close()

            return "\n".join(pages)

        except ImportError:

            return None

        except Exception:

            return None

    return None


def extract_visible_urls(text):

    if not text:
        return []

    pattern = r'https?://[^\s<>"\']+'

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return list(dict.fromkeys(matches))


def show_document_scanner():

    show_back_to_dashboard()

    show_page_header(
        "SCANNING WORKSPACE / DOCUMENT",
        "DOCUMENT SCANNER",
        "Inspect PDF and TXT documents for potentially suspicious content."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "UPLOAD DOCUMENT",
        type=["pdf", "txt"],
        key="document_upload"
    )

    if uploaded_file is None:

        with st.container(border=True):

            st.markdown("### DOCUMENT ANALYSIS")

            st.write(
                "Upload a PDF or TXT file to view its metadata, "
                "extracted content and visible URLs."
            )

        return

    max_size = 10 * 1024 * 1024

    if uploaded_file.size > max_size:

        st.error("FILE SIZE EXCEEDS THE 10 MB LIMIT.")
        return

    document_text = extract_document_text(uploaded_file)

    col1, col2, col3 = st.columns(3)

    col1.metric("FILE NAME", uploaded_file.name)

    col2.metric(
        "FILE SIZE",
        f"{uploaded_file.size / 1024:.2f} KB"
    )

    col3.metric(
        "FILE TYPE",
        uploaded_file.name.split(".")[-1].upper()
    )

    st.divider()

    if document_text is None:

        if uploaded_file.name.lower().endswith(".pdf"):

            st.warning(
                "PDF TEXT EXTRACTION IS UNAVAILABLE. "
                "CHECK WHETHER PYMUPDF IS INSTALLED."
            )

        else:

            st.warning("DOCUMENT TEXT COULD NOT BE EXTRACTED.")

    else:

        words = document_text.split()
        urls = extract_visible_urls(document_text)

        stat1, stat2, stat3 = st.columns(3)

        stat1.metric("EXTRACTED WORDS", len(words))
        stat2.metric("EXTRACTED CHARACTERS", len(document_text))
        stat3.metric("VISIBLE URLS", len(urls))

        with st.expander("VIEW EXTRACTED DOCUMENT TEXT"):

            st.text_area(
                "EXTRACTED CONTENT",
                document_text[:30000],
                height=250,
                disabled=True,
                key="document_text_preview"
            )

        with st.expander("VIEW EXTRACTED URLS"):

            if urls:

                for url in urls:
                    st.code(url)

            else:

                st.caption(
                    "NO VISIBLE HTTP OR HTTPS URLS WERE FOUND."
                )

    st.divider()

    if st.button(
        "ANALYSE DOCUMENT",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("SUBMITTING DOCUMENT FOR ANALYSIS..."):

            scan = record_request(
                "DOCUMENT SCAN",
                uploaded_file.name,
                "document",
                uploaded_file.getvalue()
            )

        if scan["status"] == "COMPLETED":

            st.success("DOCUMENT ANALYSIS COMPLETED.")

        elif scan["status"] == "UNAVAILABLE":

            st.warning(
                "DOCUMENT ACCEPTED. ANALYSIS IS CURRENTLY UNAVAILABLE."
            )

        else:

            st.error(
                scan.get("error", "ANALYSIS FAILED.")
            )

        st.info(f"SCAN ID: {scan['scan_id']}")

        if st.button(
            "VIEW DOCUMENT REPORT",
            key="document_view_report"
        ):

            navigate_to("THREAT_ANALYSIS")


# ============================================================
# 16. LOGIN LOG SCANNER
# ============================================================

def show_login_log_scanner():

    show_back_to_dashboard()

    show_page_header(
        "SCANNING WORKSPACE / AUTHENTICATION",
        "LOGIN LOG SCANNER",
        "Inspect authentication records for unusual login behaviour."
    )

    st.divider()

    st.caption(
        "Upload only authentication logs you are authorised to analyse. "
        "Remove passwords, access tokens and unnecessary personal data."
    )

    log_file = st.file_uploader(
        "UPLOAD AUTHENTICATION CSV",
        type=["csv"],
        key="login_log_upload"
    )

    if log_file is None:
        return

    try:

        log_data = pd.read_csv(
            io.BytesIO(log_file.getvalue())
        )

    except Exception as error:

        st.error(
            f"UNABLE TO READ CSV FILE: {str(error)}"
        )

        return

    if log_data.empty:

        st.error("THE UPLOADED CSV DOES NOT CONTAIN ANY DATA.")
        return

    st.success("CSV FILE READ SUCCESSFULLY.")

    st.markdown("### DATASET OVERVIEW")

    total_rows = len(log_data)
    total_columns = len(log_data.columns)

    missing_values = int(log_data.isna().sum().sum())
    duplicate_rows = int(log_data.duplicated().sum())

    stat1, stat2, stat3, stat4 = st.columns(4)

    stat1.metric("TOTAL RECORDS", total_rows)
    stat2.metric("TOTAL COLUMNS", total_columns)
    stat3.metric("MISSING VALUES", missing_values)
    stat4.metric("DUPLICATE ROWS", duplicate_rows)

    st.divider()

    st.markdown("### CSV PREVIEW")

    st.dataframe(
        log_data.head(10),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### COLUMN INFORMATION")

    column_information = pd.DataFrame({
        "COLUMN NAME": log_data.columns.astype(str),
        "DATA TYPE": log_data.dtypes.astype(str).values,
        "MISSING VALUES": log_data.isna().sum().values,
        "UNIQUE VALUES": log_data.nunique().values
    })

    st.dataframe(
        column_information,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("### COLUMN MAPPING")

    st.caption(
        "Map available CSV columns to authentication fields. "
        "Confirm required fields with the backend team."
    )

    available_columns = [
        "NOT MAPPED"
    ] + list(log_data.columns.astype(str))

    mapping_fields = [
        "USER / ACCOUNT",
        "SOURCE IP",
        "TIMESTAMP",
        "LOGIN STATUS",
        "EVENT TYPE"
    ]

    mapping = {}
    mapping_columns = st.columns(2)

    for index, field in enumerate(mapping_fields):

        with mapping_columns[index % 2]:

            mapping[field] = st.selectbox(
                field,
                available_columns,
                key=f"mapping_{field}"
            )

    st.session_state.column_mapping = mapping

    st.divider()

    st.markdown("### DATA QUALITY")

    if missing_values:

        st.warning(
            f"{missing_values} MISSING VALUES WERE FOUND."
        )

    else:

        st.success("NO MISSING VALUES WERE FOUND.")

    if duplicate_rows:

        st.warning(
            f"{duplicate_rows} DUPLICATE ROWS WERE FOUND."
        )

    else:

        st.success("NO EXACT DUPLICATE ROWS WERE FOUND.")

    st.info(
        "Repeated login events are not automatically evidence "
        "of brute force or credential stuffing. Classification "
        "requires the actual detection model and supporting evidence."
    )

    st.divider()

    if st.button(
        "ANALYSE LOGIN LOGS",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("SUBMITTING AUTHENTICATION DATA..."):

            scan = record_request(
                "LOGIN LOG SCAN",
                log_file.name,
                "login_logs",
                log_file.getvalue()
            )

        if scan["status"] == "COMPLETED":

            st.success("LOGIN LOG ANALYSIS COMPLETED.")

        elif scan["status"] == "UNAVAILABLE":

            st.warning(
                "CSV ACCEPTED. ANALYSIS IS CURRENTLY UNAVAILABLE."
            )

        else:

            st.error(
                scan.get("error", "ANALYSIS FAILED.")
            )

        st.info(f"SCAN ID: {scan['scan_id']}")

        if st.button(
            "VIEW LOGIN LOG REPORT",
            key="login_view_report"
        ):

            navigate_to("THREAT_ANALYSIS")


# ============================================================
# 17. THREAT ANALYSIS
# ============================================================

def show_threat_analysis():

    show_back_to_dashboard()

    show_page_header(
        "ANALYSIS / RESULTS",
        "THREAT ANALYSIS",
        "Review the results returned by the THREATX detection pipeline."
    )

    st.divider()

    scan = get_selected_scan()

    if scan is None:

        st.info(
            "NO SCAN HAS BEEN SELECTED. SUBMIT A REQUEST OR "
            "OPEN A PREVIOUS SCAN FROM SCAN HISTORY."
        )

        return

    result = scan.get("result") or {}

    st.markdown("### ANALYSIS INFORMATION")

    col1, col2, col3 = st.columns(3)

    col1.metric("SCAN ID", scan["scan_id"])
    col2.metric("SCAN TYPE", scan["scan_type"])
    col3.metric("ANALYSIS STATUS", scan["status"])

    st.divider()

    st.markdown("### THREAT ASSESSMENT")

    show_result_cards(result)

    st.divider()

    show_risk_assessment(result)

    st.divider()

    st.markdown("### MODEL CLASSIFICATION")

    show_model_comparison(result)

    st.divider()

    st.markdown("### AI CONTEXTUAL ASSESSMENT")

    st.write(get_result_summary(result))

    st.divider()

    st.markdown("### DETECTED INDICATORS")

    indicators = get_indicators(result)

    if indicators:

        for index, item in enumerate(indicators, start=1):

            with st.container(border=True):

                st.markdown(f"**INDICATOR {index}**")
                st.write(safe_text(item))

    else:

        st.info("NO INDICATOR DETAILS ARE AVAILABLE.")

    st.divider()

    st.markdown("### RECOMMENDED ACTIONS")

    recommendations = get_recommendations(result)

    if recommendations:

        for index, recommendation in enumerate(
            recommendations,
            start=1
        ):

            st.markdown(
                f"{index}. {safe_text(recommendation)}"
            )

    else:

        st.info(
            "RECOMMENDATIONS WILL APPEAR WHEN THE BACKEND "
            "RETURNS RECOMMENDED ACTIONS."
        )

    st.divider()

    st.markdown("### THREAT ASSESSMENT REPORT")

    with st.container(border=True):

        st.markdown("**SCAN SUMMARY**")

        st.write(f"SCAN ID: {scan['scan_id']}")
        st.write(f"INPUT TYPE: {scan['scan_type']}")
        st.write(f"DATE: {scan['submitted_at']}")
        st.write(f"STATUS: {scan['status']}")

        st.markdown("**FINAL ASSESSMENT**")

        st.write(
            f"ATTACK TYPE: {safe_text(get_result_value(result, ['threat_type', 'threat_level', 'classification']))}"
        )

        st.write(
            f"RISK CATEGORY: {get_risk_category(result)}"
        )

        st.write(
            f"RISK SCORE: {safe_text(get_result_value(result, ['risk_score', 'risk']))}"
        )

        st.write(
            f"EXPLANATION: {get_result_summary(result)}"
        )

    st.divider()

    show_report_downloads(scan)


# ============================================================
# 18. VERIFICATION AND XAI
# ============================================================

def show_verification_xai():

    show_back_to_dashboard()

    show_page_header(
        "ANALYSIS / MODEL EXPLAINABILITY",
        "VERIFICATION & XAI",
        "Examine model agreement, supporting evidence and verification results."
    )

    st.divider()

    scan = get_selected_scan()

    if scan is None:

        st.info(
            "NO ANALYSIS HAS BEEN SELECTED. RUN A SCAN OR "
            "SELECT ONE FROM SCAN HISTORY."
        )

        return

    result = scan.get("result") or {}

    verification = result.get("verification", {})

    if not isinstance(verification, dict):
        verification = {}

    st.markdown("### VERIFICATION OVERVIEW")

    status = verification.get("status", "UNAVAILABLE")
    confidence = verification.get("confidence")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "VERIFICATION STATUS",
            str(status).upper()
        )

    with col2:

        st.metric(
            "CONFIDENCE",
            f"{confidence}%"
            if isinstance(confidence, (int, float))
            else "N/A"
        )

    with col3:

        st.metric(
            "RISK CATEGORY",
            get_risk_category(result)
        )

    st.divider()

    st.markdown("### MODEL AGREEMENT")

    show_model_comparison(result)

    st.divider()

    st.markdown("### SELF-VERIFICATION RESULTS")

    st.markdown("**VERIFICATION EXPLANATION**")

    st.write(
        verification.get(
            "explanation",
            "Verification details have not been returned."
        )
    )

    st.divider()

    st.markdown("### SUPPORTING EVIDENCE")

    evidence = verification.get(
        "supporting_evidence",
        result.get("evidence", [])
    )

    if isinstance(evidence, list) and evidence:

        for index, item in enumerate(evidence, start=1):

            with st.container(border=True):

                st.markdown(f"**EVIDENCE {index}**")
                st.write(safe_text(item))

    elif isinstance(evidence, dict) and evidence:

        st.json(evidence)

    else:

        st.info(
            "SUPPORTING EVIDENCE WILL APPEAR WHEN THE "
            "VERIFICATION MODULE RETURNS IT."
        )

    st.divider()

    st.markdown("### CONTRADICTIONS AND UNCERTAINTY")

    contradictions = verification.get("contradictions", [])

    uncertainty = verification.get(
        "uncertainty",
        verification.get("limitations")
    )

    if contradictions:

        st.warning(safe_text(contradictions))

    else:

        st.caption("NO CONTRADICTION DETAILS WERE RETURNED.")

    if uncertainty:

        st.info(safe_text(uncertainty))

    else:

        st.caption("NO UNCERTAINTY DETAILS WERE RETURNED.")

    st.divider()

    st.markdown("### FEATURE IMPORTANCE")

    feature_importance = result.get("feature_importance", {})

    if isinstance(feature_importance, dict) and feature_importance:

        feature_df = pd.DataFrame(
            [
                {
                    "FEATURE": str(key),
                    "IMPORTANCE": value
                }
                for key, value in feature_importance.items()
                if isinstance(value, (int, float))
            ]
        )

        if not feature_df.empty:

            feature_df = feature_df.sort_values(
                "IMPORTANCE",
                ascending=False
            )

            st.bar_chart(
                feature_df,
                x="FEATURE",
                y="IMPORTANCE",
                horizontal=True
            )

        else:

            st.info(
                "FEATURE IMPORTANCE VALUES ARE NOT NUMERIC."
            )

    else:

        st.info(
            "FEATURE IMPORTANCE WILL APPEAR WHEN THE "
            "MODEL EXPLANATION MODULE RETURNS ITS RESULTS."
        )

    st.divider()

    st.markdown("### LLM EXPLANATION")

    st.write(get_result_summary(result))

    st.divider()

    st.markdown("### VERIFICATION SUMMARY")

    with st.container(border=True):

        st.write(
            f"MODEL VERIFICATION STATUS: {str(status).upper()}"
        )

        st.write(
            f"MODEL CONFIDENCE: "
            f"{confidence if confidence is not None else 'UNAVAILABLE'}"
        )

        st.write(
            f"RISK CATEGORY: {get_risk_category(result)}"
        )

        st.write(
            "The final assessment should be interpreted alongside "
            "the available evidence and uncertainty information."
        )


# ============================================================
# 19. SCAN HISTORY
# ============================================================

def show_scan_history():

    show_back_to_dashboard()

    show_page_header(
        "ACTIVITY / RECORDS",
        "SCAN HISTORY",
        "Review previously submitted scan requests and their reports."
    )

    st.divider()

    history = st.session_state.scan_history

    if not history:

        st.info(
            "NO SCAN HISTORY IS AVAILABLE. SUBMITTED REQUESTS "
            "WILL APPEAR HERE."
        )

        return

    history_rows = []

    for scan in history:

        history_rows.append({
            "SCAN ID": scan["scan_id"],
            "SCAN TYPE": scan["scan_type"],
            "INPUT": scan["input"],
            "DATE": scan["submitted_at"],
            "STATUS": scan["status"]
        })

    st.dataframe(
        pd.DataFrame(history_rows),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("### OPEN INDIVIDUAL REPORT")

    scan_options = {
        (
            f"{scan['scan_id']} | "
            f"{scan['scan_type']} | "
            f"{scan['submitted_at']}"
        ): scan["scan_id"]
        for scan in history
    }

    selected_label = st.selectbox(
        "SELECT SCAN",
        list(scan_options.keys())
    )

    if st.button(
        "OPEN SELECTED REPORT",
        type="primary",
        use_container_width=True
    ):

        scan_id = scan_options[selected_label]

        select_scan(scan_id)

        navigate_to("THREAT_ANALYSIS")

    st.divider()

    if st.button(
        "CLEAR SCAN HISTORY",
        key="clear_all_history"
    ):

        st.session_state.scan_history = []
        st.session_state.analysis_result = None
        st.session_state.selected_scan_id = None

        st.rerun()

    st.caption(
        "History is currently stored in Streamlit session state. "
        "Persistent storage can be added through SQLite."
    )


# ============================================================
# 20. ANALYTICS DASHBOARD
# ============================================================

def show_analytics():

    show_back_to_dashboard()

    show_page_header(
        "INSIGHTS / MONITORING",
        "SECURITY ANALYTICS",
        "Overview of scan activity and available analysis results."
    )

    st.divider()

    history = st.session_state.scan_history

    total = len(history)

    completed = sum(
        scan["status"] == "COMPLETED"
        for scan in history
    )

    unavailable = sum(
        scan["status"] == "UNAVAILABLE"
        for scan in history
    )

    failed = sum(
        scan["status"] == "FAILED"
        for scan in history
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("TOTAL REQUESTS", total)
    col2.metric("COMPLETED", completed)
    col3.metric("UNAVAILABLE", unavailable)
    col4.metric("FAILED", failed)

    st.divider()

    st.markdown("### SCAN CATEGORY DISTRIBUTION")

    if history:

        counts = Counter(
            scan["scan_type"]
            for scan in history
        )

        category_df = pd.DataFrame(
            list(counts.items()),
            columns=["SCAN TYPE", "REQUESTS"]
        )

        st.bar_chart(
            category_df,
            x="SCAN TYPE",
            y="REQUESTS"
        )

        st.markdown("### SCAN STATUS DISTRIBUTION")

        status_counts = Counter(
            scan["status"]
            for scan in history
        )

        status_df = pd.DataFrame(
            list(status_counts.items()),
            columns=["STATUS", "COUNT"]
        )

        st.bar_chart(
            status_df,
            x="STATUS",
            y="COUNT"
        )

    else:

        st.info(
            "ANALYTICS WILL POPULATE AS SCAN REQUESTS ARE SUBMITTED."
        )

    st.caption(
        "These charts show frontend request statistics, not "
        "validated threat prevalence or model performance."
    )


# ============================================================
# 21. ABOUT THREATX / PROJECT OVERVIEW
# ============================================================

def show_about():

    show_back_to_dashboard()

    show_page_header(
        "PROJECT INFORMATION",
        "ABOUT THREATX",
        "A hybrid quantum machine learning and self-verifying "
        "framework for explainable cyber threat detection."
    )

    st.divider()

    render_project_overview()


def render_project_overview():

    st.markdown("""
    <style>
    .overview-title {
        color: #263B30;
        font-size: 30px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .overview-subtitle {
        color: #718078;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .overview-card {
        background: #F7F9F7;
        border: 1px solid #E1E9E2;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        height: 100%;
    }

    .overview-card h4 {
        color: #365844;
        font-size: 17px;
        margin-bottom: 10px;
    }

    .overview-card p, .overview-card li {
        color: #4F5D54;
        font-size: 14px;
        line-height: 1.65;
    }

    .overview-section {
        color: #263B30;
        font-size: 21px;
        font-weight: 700;
        margin-top: 28px;
        margin-bottom: 14px;
    }

    .architecture-box {
        background: #F7F9F7;
        border: 1px solid #DCE6DE;
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        color: #304C3A;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .architecture-detail {
        color: #68766D;
        font-size: 13px;
        font-weight: 400;
        margin-top: 5px;
    }

    .research-note {
        background: #F0F5F0;
        border-left: 4px solid #789B83;
        padding: 15px;
        border-radius: 6px;
        color: #405647;
        line-height: 1.6;
        margin-top: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    **THREATX – Hybrid Quantum-AI Cyber Threat Detection and
    Self-Verification System** is a cybersecurity research project
    that integrates Quantum Machine Learning (QML), Large Language
    Models (LLMs), Self-Verification and Explainable AI (XAI).

    The system aims to detect and analyse potential cyber threats
    by combining numerical pattern recognition, contextual intelligence
    and evidence-based verification.

    Unlike conventional detection systems that provide a prediction
    without validating its explanation, THREATX introduces an additional
    verification layer to examine whether the available evidence
    supports the generated threat assessment.
    """)

    st.markdown("""
    <div class="research-note">
        <b>CORE RESEARCH OBJECTIVE</b><br>
        To investigate whether combining Quantum Machine Learning,
        contextual AI analysis and evidence-based self-verification
        can produce more reliable and explainable cyber threat assessments
        than individual machine learning models.
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="overview-section">PROJECT DETAILS</div>',
        unsafe_allow_html=True
    )

    details = [
        ("Project Name", "THREATX"),
        ("Domain", "Cybersecurity and Artificial Intelligence"),
        ("Subdomains", "Quantum ML, Generative AI and Explainable AI"),
        ("Classical Algorithm", "Support Vector Machine (SVM)"),
        ("Quantum Algorithm", "Quantum Support Vector Machine (QSVM)"),
        ("LLM", "Gemini Flash"),
        ("Verification", "Chain-of-Verification inspired framework"),
        ("Deployment", "Streamlit Web Application")
    ]

    detail_cols = st.columns(3)

    for index, (heading, value) in enumerate(details):

        with detail_cols[index % 3]:

            st.markdown(f"""
            <div class="overview-card">
                <p style="color:#718078; margin-bottom:5px;">
                    {heading.upper()}
                </p>
                <h4>{value}</h4>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="overview-section">CYBER THREATS COVERED</div>',
        unsafe_allow_html=True
    )

    threat_cols = st.columns(3)

    threats = [
        {
            "title": "PHISHING",
            "description": (
                "Detection of suspicious URLs and deceptive document "
                "content designed to impersonate trusted organisations "
                "or obtain sensitive information."
            ),
            "indicators": [
                "Suspicious URL characteristics",
                "Urgent or misleading messages",
                "Requests for credentials"
            ]
        },
        {
            "title": "BRUTE FORCE ATTACK",
            "description": (
                "Identification of repeated login attempts that may "
                "indicate attempts to guess account credentials."
            ),
            "indicators": [
                "Frequent failed logins",
                "Repeated attempts against accounts",
                "Abnormal login intervals"
            ]
        },
        {
            "title": "CREDENTIAL STUFFING",
            "description": (
                "Identification of suspicious authentication patterns "
                "that may involve reused compromised credentials "
                "across multiple accounts."
            ),
            "indicators": [
                "Multiple targeted accounts",
                "Abnormal authentication patterns",
                "Repeated login attempts"
            ]
        }
    ]

    for col, threat in zip(threat_cols, threats):

        with col:

            indicators_html = "".join(
                f"<li>{item}</li>" for item in threat["indicators"]
            )

            st.markdown(f"""
            <div class="overview-card">
                <h4>{threat["title"]}</h4>
                <p>{threat["description"]}</p>
                <b style="color:#365844;">DETECTION INDICATORS</b>
                <ul>{indicators_html}</ul>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="overview-section">SYSTEM ARCHITECTURE</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    The THREATX architecture consists of two major workflows:

    - **Offline workflow:** Dataset collection, preprocessing,
      model training and experimental evaluation.
    - **Online workflow:** Input processing, threat prediction,
      contextual analysis, verification and report generation.
    """)

    architecture = [
        (
            "INPUT LAYER",
            "URLs | PDF/TXT Documents | Authentication CSV Logs"
        ),
        (
            "BACKEND PROCESSING",
            "Input validation | Data extraction | Feature preprocessing"
        ),
        (
            "INTELLIGENCE LAYER",
            "Classical SVM and QSVM classification | Gemini Flash analysis"
        ),
        (
            "SELF-VERIFICATION",
            "Evidence checking | Contradiction detection | Decision validation"
        ),
        (
            "FINAL THREAT ASSESSMENT",
            "Risk level | Threat classification | Evidence | Recommendations"
        )
    ]

    for heading, description in architecture:

        st.markdown(f"""
        <div class="architecture-box">
            {heading}
            <div class="architecture-detail">{description}</div>
        </div>
        """, unsafe_allow_html=True)

        if heading != "FINAL THREAT ASSESSMENT":

            st.markdown(
                "<div style='text-align:center;color:#789B83;"
                "font-size:20px;margin-top:-5px;margin-bottom:3px;'>↓</div>",
                unsafe_allow_html=True
            )

    st.markdown(
        '<div class="overview-section">DETECTION WORKFLOWS</div>',
        unsafe_allow_html=True
    )

    workflows = [
        (
            "URL SCANNER",
            [
                "Accepts a user-provided URL.",
                "Validates URL formatting without automatically visiting it.",
                "Extracts numerical URL features.",
                "Performs QSVM classification and Gemini contextual analysis.",
                "Verifies available evidence and generates a threat report."
            ]
        ),
        (
            "DOCUMENT SCANNER",
            [
                "Accepts PDF and TXT documents.",
                "Extracts document text and available URLs.",
                "Analyses extracted links using QML.",
                "Uses Gemini to identify contextual phishing indicators.",
                "Reports when QML analysis is unavailable, such as when no URL is present."
            ]
        ),
        (
            "LOGIN LOG SCANNER",
            [
                "Accepts authentication CSV files.",
                "Validates columns and timestamps.",
                "Groups login events into behavioural windows.",
                "Extracts authentication features for QSVM classification.",
                "Identifies normal activity, brute force or suspected credential stuffing."
            ]
        )
    ]

    for title, steps in workflows:

        with st.expander(title, expanded=False):

            for step in steps:
                st.markdown(f"- {step}")

    st.markdown(
        '<div class="overview-section">CORE SYSTEM MODULES</div>',
        unsafe_allow_html=True
    )

    modules = [
        (
            "QUANTUM MACHINE LEARNING",
            "Develops and evaluates classical SVM and QSVM classifiers for phishing and authentication attack detection."
        ),
        (
            "FRONTEND DEVELOPMENT",
            "Provides the Streamlit interface, input forms, navigation, dashboards and threat assessment reports."
        ),
        (
            "BACKEND DEVELOPMENT",
            "Handles input validation, file processing, feature extraction and integration of all system components."
        ),
        (
            "LLM INTEGRATION",
            "Uses Gemini Flash for contextual threat analysis and structured evidence-based assessments."
        ),
        (
            "SELF-VERIFICATION & XAI",
            "Checks supporting evidence, identifies contradictions, handles uncertainty and explains system decisions."
        )
    ]

    for i in range(0, len(modules), 2):

        cols = st.columns(2)

        for j, col in enumerate(cols):

            if i + j < len(modules):

                title, description = modules[i + j]

                with col:

                    st.markdown(f"""
                    <div class="overview-card">
                        <h4>{title}</h4>
                        <p>{description}</p>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="overview-section">SELF-VERIFICATION & EXPLAINABILITY</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    THREATX incorporates a Chain-of-Verification inspired approach
    to check whether AI-generated claims are supported by the
    original input evidence.

    **Verification stages:**

    1. Generate an initial threat assessment.
    2. Form verification questions based on the assessment.
    3. Independently examine the original evidence.
    4. Perform deterministic checks using Python.
    5. Compare QML and LLM classifications.
    6. Generate a verified assessment, retaining uncertainty where
       the evidence is insufficient.

    **Explainability is provided at three levels:**
    """)

    xai_cols = st.columns(3)

    xai_items = [
        (
            "NUMERICAL EXPLAINABILITY",
            "Displays extracted numerical features and model-level feature contributions."
        ),
        (
            "CONTEXTUAL EXPLAINABILITY",
            "Displays relevant text, URL characteristics and evidence identified during LLM analysis."
        ),
        (
            "DECISION EXPLAINABILITY",
            "Explains why the verification engine accepted or questioned a prediction."
        )
    ]

    for col, (title, description) in zip(xai_cols, xai_items):

        with col:

            st.markdown(f"""
            <div class="overview-card">
                <h4>{title}</h4>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="overview-section">RESEARCH OBJECTIVES</div>',
        unsafe_allow_html=True
    )

    objectives = [
        "Compare the classification performance of QSVM and classical SVM.",
        "Investigate whether contextual LLM analysis improves threat detection.",
        "Evaluate whether self-verification reduces unsupported claims and incorrect assessments.",
        "Provide traceable, evidence-grounded explanations for threat predictions.",
        "Measure accuracy, precision, recall, F1-score, inference time and computational cost."
    ]

    for objective in objectives:
        st.markdown(f"- {objective}")

    st.markdown("""
    <div class="research-note">
        <b>THREATX RESEARCH VISION</b><br>
        THREATX aims to move beyond traditional threat classification
        by combining machine learning detection, contextual intelligence,
        evidence-based verification and explainable decision-making.
        Its effectiveness will be established through systematic
        experimentation and comparative evaluation.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# 22. DASHBOARD
# ============================================================

def show_dashboard():

    brand_col, status_col = st.columns([5, 1])

    with brand_col:

        st.markdown(
            '<div class="threatx-eyebrow">'
            'CYBERSECURITY RESEARCH AND ANALYSIS PLATFORM'
            '</div>',
            unsafe_allow_html=True
        )

        st.title("THREATX")

    with status_col:

        st.write("")

        st.markdown(
            '<div class="system-badge">FRONTEND ACTIVE</div>',
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="threatx-subtitle">'
        'HYBRID QUANTUM MACHINE LEARNING AND SELF-VERIFYING '
        'LLM FRAMEWORK FOR EXPLAINABLE CYBER THREAT DETECTION'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown(
        '<div class="dashboard-intro">'
        '<b>DETECT. VERIFY. DEFEND.</b><br><br>'
        'A unified platform for examining phishing URLs, '
        'suspicious documents and authentication activity '
        'through classical machine learning, quantum machine '
        'learning, contextual AI assessment and verification.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # SECURITY OVERVIEW

    st.markdown("## SECURITY OVERVIEW")

    history = st.session_state.scan_history

    total_scans = len(history)

    completed = sum(
        scan["status"] == "COMPLETED"
        for scan in history
    )

    pending = sum(
        scan["status"] in {"PROCESSING", "UNAVAILABLE"}
        for scan in history
    )

    threats = 0

    for scan in history:

        result = scan.get("result") or {}

        threat = get_result_value(
            result,
            ["threat_type", "threat_level", "classification"],
            ""
        )

        if str(threat).upper() in {
            "PHISHING",
            "BRUTE FORCE",
            "SUSPECTED CREDENTIAL STUFFING",
            "MALICIOUS",
            "SUSPICIOUS"
        }:

            if scan["status"] == "COMPLETED":
                threats += 1

    stat1, stat2, stat3, stat4 = st.columns(4)

    stat1.metric("TOTAL SCAN REQUESTS", total_scans)
    stat2.metric("COMPLETED ANALYSES", completed)
    stat3.metric("PENDING / UNAVAILABLE", pending)
    stat4.metric("THREATS FLAGGED", threats)

    st.caption(
        "Statistics are based on the current Streamlit session."
    )

    st.divider()

    # DETECTION PIPELINE

    show_pipeline_cards()

    st.divider()

    # PRIMARY WORKSPACES

    st.markdown("## SCANNING WORKSPACES")

    section_description(
        "Select an input type to begin a cybersecurity assessment."
    )

    st.write("")

    row1, row2, row3 = st.columns(3, gap="medium")

    show_navigation_card(
        row1,
        "URL SCANNER",
        "Inspect website addresses for phishing-related "
        "characteristics and suspicious patterns.",
        "URL_SCANNER",
        "WEB SECURITY"
    )

    show_navigation_card(
        row2,
        "DOCUMENT SCANNER",
        "Upload PDF or TXT files to extract content "
        "and visible URLs for inspection.",
        "DOCUMENT_SCANNER",
        "DOCUMENT SECURITY"
    )

    show_navigation_card(
        row3,
        "LOGIN LOG SCANNER",
        "Examine authentication records for unusual "
        "login behaviour and suspicious patterns.",
        "LOGIN_LOG_SCANNER",
        "AUTHENTICATION SECURITY"
    )

    st.divider()

    # SECONDARY NAVIGATION

    st.markdown("## ANALYSIS AND MONITORING")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        with st.container(border=True):

            st.markdown("**THREAT ANALYSIS**")

            st.caption(
                "View detection results and risk assessments."
            )

            if st.button(
                "OPEN RESULTS",
                key="dashboard_results",
                use_container_width=True
            ):

                navigate_to("THREAT_ANALYSIS")

    with col2:

        with st.container(border=True):

            st.markdown("**VERIFICATION & XAI**")

            st.caption(
                "Review evidence and model explanations."
            )

            if st.button(
                "OPEN VERIFICATION",
                key="dashboard_xai",
                use_container_width=True
            ):

                navigate_to("VERIFICATION_XAI")

    with col3:

        with st.container(border=True):

            st.markdown("**SCAN HISTORY**")

            st.caption(
                "Review previous scan requests."
            )

            if st.button(
                "VIEW HISTORY",
                key="dashboard_history",
                use_container_width=True
            ):

                navigate_to("SCAN_HISTORY")

    with col4:

        with st.container(border=True):

            st.markdown("**SECURITY ANALYTICS**")

            st.caption(
                "View request and activity statistics."
            )

            if st.button(
                "VIEW ANALYTICS",
                key="dashboard_analytics",
                use_container_width=True
            ):

                navigate_to("ANALYTICS")

    st.divider()

    # RECENT ACTIVITY

    st.markdown("## RECENT SCAN ACTIVITY")

    section_description(
        "Latest scan requests submitted during this session."
    )

    if history:

        recent = []

        for scan in history[:5]:

            recent.append({
                "SCAN ID": scan["scan_id"],
                "SCAN TYPE": scan["scan_type"],
                "INPUT": scan["input"],
                "DATE": scan["submitted_at"],
                "STATUS": scan["status"]
            })

        st.dataframe(
            pd.DataFrame(recent),
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "VIEW ALL SCAN HISTORY",
            key="dashboard_all_history"
        ):

            navigate_to("SCAN_HISTORY")

    else:

        with st.container(border=True):

            st.markdown("**NO RECENT SCAN ACTIVITY**")

            st.caption(
                "Your submitted scan requests will appear here."
            )

    st.divider()

    if st.button(
        "ABOUT THREATX",
        key="dashboard_about"
    ):

        navigate_to("ABOUT_THREATX")

    st.caption(
        "THREATX | HYBRID QUANTUM MACHINE LEARNING | "
        "SELF-VERIFICATION | EXPLAINABLE CYBER THREAT DETECTION"
    )


# ============================================================
# 23. PAGE ROUTER
# ============================================================

page = st.session_state.page

if page == "DASHBOARD":

    show_dashboard()

elif page == "URL_SCANNER":

    show_url_scanner()

elif page == "DOCUMENT_SCANNER":

    show_document_scanner()

elif page == "LOGIN_LOG_SCANNER":

    show_login_log_scanner()

elif page == "THREAT_ANALYSIS":

    show_threat_analysis()

elif page == "VERIFICATION_XAI":

    show_verification_xai()

elif page == "SCAN_HISTORY":

    show_scan_history()

elif page == "ANALYTICS":

    show_analytics()

elif page == "ABOUT_THREATX":

    show_about()

else:

    st.warning("PAGE NOT FOUND.")

    if st.button("RETURN TO DASHBOARD"):

        navigate_to("DASHBOARD")
