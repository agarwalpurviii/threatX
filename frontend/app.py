
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
import json
import io

import pandas as pd
import streamlit as st


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="THREATX",
    page_icon="T",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# 2. CSS
# ==================================================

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
            max-width: 1250px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .threatx-eyebrow {
            color: #557568;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.13em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }

        .threatx-subtitle {
            color: #737B76;
            font-size: 0.98rem;
            line-height: 1.6;
            margin-top: -0.4rem;
        }

        .dashboard-intro {
            color: #58635D;
            font-size: 0.96rem;
            line-height: 1.7;
            max-width: 850px;
            margin-top: 0.5rem;
        }

        .system-badge {
            display: inline-block;
            background: #E8F0E9;
            color: #405F53;
            border: 1px solid #D5E2D7;
            border-radius: 20px;
            padding: 7px 13px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-align: center;
        }

        .nav-card-title {
            color: #26332D;
            font-size: 1.05rem;
            font-weight: 700;
            margin-bottom: 0.4rem;
            text-transform: uppercase;
        }

        .nav-card-description {
            color: #737B76;
            font-size: 0.88rem;
            line-height: 1.55;
            min-height: 3rem;
        }

        .section-description {
            color: #737B76;
            font-size: 0.9rem;
            margin-top: -0.5rem;
        }

        .architecture-step {
            background: #F4F7F4;
            border: 1px solid #E0E7E0;
            border-radius: 10px;
            padding: 15px 10px;
            text-align: center;
            min-height: 105px;
        }

        .architecture-step-title {
            color: #263F35;
            font-size: 0.91rem;
            font-weight: 700;
            margin-bottom: 6px;
        }

        .architecture-step-description {
            color: #737B76;
            font-size: 0.77rem;
            line-height: 1.4;
        }

        .architecture-number {
            color: #648473;
            font-size: 0.73rem;
            font-weight: 700;
            margin-bottom: 7px;
        }

        .status-active {
            color: #34724E;
            background: #E8F3EB;
            border: 1px solid #D2E6D7;
            padding: 4px 9px;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 700;
        }

        .status-pending {
            color: #896A36;
            background: #F8F2E7;
            border: 1px solid #EBDFC5;
            padding: 4px 9px;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 700;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF;
            border-color: #E1E5DF !important;
            border-radius: 12px !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] > div {
            border-radius: 12px !important;
        }

        .stButton > button {
            width: 100%;
            border-radius: 8px;
            font-weight: 600;
        }

        div[data-testid="stMetric"] {
            background: #F7F9F7;
            border: 1px solid #E4E9E3;
            border-radius: 10px;
            padding: 15px;
        }

        h1, h2, h3 {
            color: #263F35;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


load_css()


# ==================================================
# 3. SESSION STATE
# ==================================================

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "pending_request" not in st.session_state:
    st.session_state.pending_request = None

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "page" not in st.session_state:
    st.session_state.page = "DASHBOARD"


# ==================================================
# 4. NAVIGATION FUNCTIONS
# ==================================================

def navigate_to(page_name):

    st.session_state.page = page_name
    st.rerun()


def show_page_header(eyebrow, title, description=None):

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


def show_back_to_dashboard():

    if st.button(
        "BACK TO DASHBOARD",
        key="back_to_dashboard"
    ):
        navigate_to("DASHBOARD")

    st.write("")


# ==================================================
# 5. SCAN REQUEST FUNCTIONS
# ==================================================

def record_request(scan_type, file_or_input):

    request = {
        "scan_type": scan_type,
        "input": file_or_input,
        "submitted_at": datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        ),
        "status": "AWAITING BACKEND INTEGRATION"
    }

    st.session_state.pending_request = request

    st.session_state.scan_history.insert(
        0,
        {
            "SCAN TYPE": scan_type.upper(),
            "INPUT": file_or_input,
            "DATE": request["submitted_at"],
            "STATUS": request["status"]
        }
    )

    st.success(
        "YOUR REQUEST HAS BEEN SAVED SUCCESSFULLY."
    )

    st.info(
        "The backend scanning pipeline is not connected yet. "
        "No real threat prediction has been generated."
    )


def show_pending_message():

    st.info(
        "Analysis results will appear here after the backend "
        "and machine learning modules are integrated."
    )


def show_result_cards(result):

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "RISK SCORE",
            f"{result.get('risk_score', 'N/A')}/100"
        )

    with col2:
        st.metric(
            "THREAT LEVEL",
            str(
                result.get(
                    "threat_level",
                    "UNAVAILABLE"
                )
            ).upper()
        )

    with col3:
        st.metric(
            "THREAT INDICATORS",
            result.get("indicators", "N/A")
        )


# ==================================================
# 6. DASHBOARD NAVIGATION CARDS
# ==================================================

def show_navigation_card(
    column,
    title,
    description,
    page_name
):

    with column:

        with st.container(border=True):

            st.markdown(
                f'<div class="nav-card-title">'
                f'{title}</div>',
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


# ==================================================
# 7. SYSTEM STATUS
# ==================================================

def show_system_status():

    st.markdown("## SYSTEM STATUS")

    st.markdown(
        '<div class="section-description">'
        'Current integration status of the THREATX components.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    status_data = [
        ("FRONTEND", "ACTIVE", True),
        ("BACKEND", "PENDING", False),
        ("ML MODEL", "PENDING", False),
        ("QML MODULE", "PENDING", False),
        ("AI MODULE", "PENDING", False),
        ("XAI MODULE", "PENDING", False)
    ]

    columns = st.columns(3)

    for index, (component, status, active) in enumerate(
        status_data
    ):

        with columns[index % 3]:

            with st.container(border=True):

                st.markdown(f"**{component}**")

                if active:
                    st.markdown(
                        '<span class="status-active">'
                        'ACTIVE</span>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        '<span class="status-pending">'
                        'PENDING</span>',
                        unsafe_allow_html=True
                    )

    st.caption(
        "Component statuses should be updated when the "
        "corresponding backend modules are integrated."
    )


# ==================================================
# 8. ARCHITECTURE OVERVIEW
# ==================================================

def show_architecture():

    st.markdown("## THREATX DETECTION ARCHITECTURE")

    st.markdown(
        '<div class="section-description">'
        'An overview of how information moves through the '
        'cyber threat detection pipeline.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    architecture_steps = [
        (
            "01",
            "USER INPUT",
            "URL, PDF, TXT or login logs"
        ),
        (
            "02",
            "DATA PROCESSING",
            "Extraction and preprocessing"
        ),
        (
            "03",
            "ML + QML DETECTION",
            "Hybrid threat classification"
        ),
        (
            "04",
            "AI ANALYSIS",
            "Contextual explanation"
        ),
        (
            "05",
            "VERIFICATION + XAI",
            "Consistency and explainability"
        ),
        (
            "06",
            "FINAL RESULTS",
            "Risk score and threat assessment"
        )
    ]

    for start in range(0, len(architecture_steps), 3):

        columns = st.columns(3)

        for column, step in zip(
            columns,
            architecture_steps[start:start + 3]
        ):

            number, title, description = step

            with column:

                st.markdown(
                    f"""
                    <div class="architecture-step">
                        <div class="architecture-number">
                            STEP {number}
                        </div>
                        <div class="architecture-step-title">
                            {title}
                        </div>
                        <div class="architecture-step-description">
                            {description}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        if start == 0:
            st.markdown(
                '<div style="text-align:center; '
                'color:#789080; padding:8px;">'
                'PROCESSING CONTINUES'
                '</div>',
                unsafe_allow_html=True
            )


# ==================================================
# 9. CURRENT PAGE
# ==================================================

page = st.session_state.page


# ==================================================
# 10. DASHBOARD
# ==================================================

if page == "DASHBOARD":

    # HEADER

    brand_col, status_col = st.columns([5, 1])

    with brand_col:

        st.markdown(
            '<div class="threatx-eyebrow">'
            'CYBERSECURITY ANALYSIS PLATFORM'
            '</div>',
            unsafe_allow_html=True
        )

        st.title("THREATX")

    with status_col:

        st.write("")

        st.markdown(
            '<div class="system-badge">'
            'FRONTEND ACTIVE'
            '</div>',
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="threatx-subtitle">'
        'Hybrid Quantum-AI Cyber Threat Detection and '
        'Self-Verification System'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="dashboard-intro">'
        'Welcome to THREATX. Analyse URLs, documents and '
        'authentication logs through a unified cybersecurity '
        'platform powered by machine learning, quantum machine '
        'learning, AI-based analysis and explainability.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.divider()

    # SECURITY OVERVIEW

    st.markdown("## SECURITY OVERVIEW")

    total_scans = len(st.session_state.scan_history)

    stat1, stat2, stat3, stat4 = st.columns(4)

    with stat1:

        with st.container(border=True):

            st.metric(
                "TOTAL SCAN REQUESTS",
                total_scans
            )

            st.caption("Requests submitted this session")

    with stat2:

        with st.container(border=True):

            st.metric(
                "THREATS DETECTED",
                "PENDING"
            )

            st.caption("Awaiting model integration")

    with stat3:

        with st.container(border=True):

            st.metric(
                "DETECTION ENGINE",
                "ML + QML"
            )

            st.caption("Hybrid detection architecture")

    with stat4:

        with st.container(border=True):

            st.metric(
                "EXPLAINABILITY",
                "XAI"
            )

            st.caption("Model interpretation and verification")

    st.write("")
    st.divider()

    # EXPLORE THREATX

    st.markdown("## EXPLORE THREATX")

    st.markdown(
        '<div class="section-description">'
        'Select a module to access its dedicated workspace.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    row1_col1, row1_col2, row1_col3 = st.columns(
        3,
        gap="medium"
    )

    show_navigation_card(
        row1_col1,
        "URL SCANNER",
        "Submit a URL for suspicious-link analysis "
        "and phishing-related checks.",
        "URL_SCANNER"
    )

    show_navigation_card(
        row1_col2,
        "DOCUMENT SCANNER",
        "Upload PDF or TXT documents for inspection "
        "and cybersecurity analysis.",
        "DOCUMENT_SCANNER"
    )

    show_navigation_card(
        row1_col3,
        "LOGIN LOG SCANNER",
        "Examine CSV authentication logs for unusual "
        "login activity.",
        "LOGIN_LOG_SCANNER"
    )

    st.write("")

    row2_col1, row2_col2, row2_col3 = st.columns(
        3,
        gap="medium"
    )

    show_navigation_card(
        row2_col1,
        "THREAT ANALYSIS",
        "View risk scores, threat classifications "
        "and detected indicators.",
        "THREAT_ANALYSIS"
    )

    show_navigation_card(
        row2_col2,
        "VERIFICATION & XAI",
        "Explore model verification, feature importance "
        "and prediction explanations.",
        "VERIFICATION_XAI"
    )

    show_navigation_card(
        row2_col3,
        "ABOUT THREATX",
        "Learn about project objectives, technologies "
        "and the detection workflow.",
        "ABOUT_THREATX"
    )

    st.write("")
    st.divider()

    # SYSTEM STATUS

    show_system_status()

    st.divider()

    # ARCHITECTURE

    show_architecture()

    st.divider()

    # RECENT ACTIVITY

    st.markdown("## RECENT SCAN ACTIVITY")

    st.markdown(
        '<div class="section-description">'
        'A record of scan requests submitted during this session.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.session_state.scan_history:

        activity_col, clear_col = st.columns([5, 1])

        with clear_col:

            if st.button(
                "CLEAR HISTORY",
                key="clear_history"
            ):

                st.session_state.scan_history = []
                st.session_state.pending_request = None
                st.rerun()

        activity_df = pd.DataFrame(
            st.session_state.scan_history
        )

        st.dataframe(
            activity_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        with st.container(border=True):

            st.caption(
                "NO RECENT SCAN ACTIVITY"
            )

            st.write(
                "Your submitted scan requests will appear here."
            )

    st.write("")
    st.divider()

    st.caption(
        "THREATX | HYBRID QUANTUM-AI CYBER THREAT DETECTION "
        "| SELF-VERIFICATION SYSTEM"
    )


# ==================================================
# 11. URL SCANNER
# ==================================================

elif page == "URL_SCANNER":

    show_back_to_dashboard()

    show_page_header(
        "SCANNING WORKSPACE / URL",
        "URL SCANNER",
        "Submit a URL for analysis by the THREATX detection pipeline."
    )

    st.divider()

    st.subheader("ENTER URL")

    with st.form("url_scan_form"):

        url = st.text_input(
            "URL",
            placeholder="https://example.com"
        )

        submitted = st.form_submit_button(
            "ANALYSE URL",
            type="primary",
            use_container_width=True
        )

    if submitted:

        cleaned_url = url.strip()
        parsed_url = urlparse(cleaned_url)

        if not cleaned_url:

            st.error("PLEASE ENTER A URL.")

        elif (
            parsed_url.scheme.lower() not in ["http", "https"]
            or not parsed_url.netloc
            or not parsed_url.hostname
        ):

            st.error(
                "ENTER A VALID URL BEGINNING WITH "
                "HTTP:// OR HTTPS://."
            )

        else:

            record_request(
                "URL SCAN",
                cleaned_url
            )

    st.divider()


# ==================================================
# 12. DOCUMENT SCANNER
# ==================================================

elif page == "DOCUMENT_SCANNER":

    show_back_to_dashboard()

    show_page_header(
        "SCANNING WORKSPACE / DOCUMENT",
        "DOCUMENT SCANNER",
        "Upload a PDF or TXT document for cybersecurity analysis."
    )

    st.divider()

    st.subheader("UPLOAD YOUR DOCUMENT")

    uploaded_file = st.file_uploader(
        "CHOOSE A PDF OR TXT FILE",
        type=["pdf", "txt"],
        key="document_upload"
    )

    if uploaded_file is not None:

        max_size = 10 * 1024 * 1024

        if uploaded_file.size > max_size:

            st.error(
                "FILE SIZE EXCEEDS THE 10 MB LIMIT."
            )

        else:

            st.success(
                "DOCUMENT UPLOADED SUCCESSFULLY!"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.write("**FILE NAME:**")
                st.write(uploaded_file.name)

            with col2:

                st.write("**FILE SIZE:**")
                st.write(
                    f"{uploaded_file.size / 1024:.2f} KB"
                )

            st.write("**FILE TYPE:**", uploaded_file.type)

            if uploaded_file.name.lower().endswith(".txt"):

                st.subheader("DOCUMENT PREVIEW")

                document_text = uploaded_file.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                st.text_area(
                    "TEXT CONTENT",
                    document_text,
                    height=200,
                    disabled=True
                )

            if st.button(
                "ANALYSE DOCUMENT",
                type="primary",
                use_container_width=True,
                key="analyse_document"
            ):

                record_request(
                    "DOCUMENT SCAN",
                    uploaded_file.name
                )

                st.session_state.pending_request["file_bytes"] = (
                    uploaded_file.getvalue()
                )


# ==================================================
# 13. LOGIN LOG SCANNER
# ==================================================

elif page == "LOGIN_LOG_SCANNER":

    show_back_to_dashboard()

    show_page_header(
        "SCANNING WORKSPACE / AUTHENTICATION",
        "LOGIN LOG SCANNER",
        "Upload a CSV file containing authentication logs for analysis."
    )

    st.divider()

    st.subheader("UPLOAD LOGIN LOGS")

    st.caption(
        "Upload only logs you are authorised to analyse. "
        "Remove passwords, tokens and unnecessary personal information."
    )

    log_file = st.file_uploader(
        "CHOOSE A CSV FILE",
        type=["csv"],
        key="login_log_upload"
    )

    if log_file is not None:

        try:

            log_data = pd.read_csv(
                io.BytesIO(log_file.getvalue())
            )

            st.success(
                "CSV FILE UPLOADED SUCCESSFULLY!"
            )

            st.subheader("FILE INFORMATION")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "TOTAL ROWS",
                    len(log_data)
                )

            with col2:

                st.metric(
                    "TOTAL COLUMNS",
                    len(log_data.columns)
                )

            st.subheader("CSV PREVIEW")

            st.dataframe(
                log_data.head(5),
                use_container_width=True
            )

            st.subheader("AVAILABLE COLUMNS")

            st.write(
                ", ".join(map(str, log_data.columns))
            )

            if st.button(
                "ANALYSE LOGIN LOGS",
                type="primary",
                use_container_width=True,
                key="analyse_login_logs"
            ):

                record_request(
                    "LOGIN LOG SCAN",
                    log_file.name
                )

                st.session_state.pending_request["file_bytes"] = (
                    log_file.getvalue()
                )

        except Exception:

            st.error(
                "UNABLE TO READ THIS CSV FILE. "
                "PLEASE CHECK THAT THE FILE IS VALID."
            )


# ==================================================
# 14. THREAT ANALYSIS
# ==================================================

elif page == "THREAT_ANALYSIS":

    show_back_to_dashboard()

    show_page_header(
        "ANALYSIS / RESULTS",
        "THREAT ANALYSIS",
        "View the threat detection results generated by the THREATX pipeline."
    )

    st.divider()

    result = st.session_state.analysis_result

    if result is None:

        show_pending_message()

    else:

        st.subheader("ANALYSIS SUMMARY")

        show_result_cards(result)

        st.divider()

        st.subheader("RISK ASSESSMENT")

        risk_score = result.get("risk_score")

        if isinstance(risk_score, (int, float)):

            st.write(
                f"OVERALL RISK SCORE: {risk_score}/100"
            )

            st.progress(
                max(0, min(100, int(risk_score)))
            )

        else:

            st.write("RISK SCORE IS UNAVAILABLE.")

        st.divider()

        st.subheader("AI ANALYSIS SUMMARY")

        st.write(
            result.get(
                "ai_explanation",
                "No AI explanation is available."
            )
        )

        st.divider()

        st.subheader("DETECTED INDICATORS")

        indicators_data = result.get(
            "detected_indicators",
            []
        )

        if indicators_data:

            st.write(indicators_data)

        else:

            st.info(
                "No indicator details were returned."
            )

        report_json = json.dumps(
            result,
            indent=4,
            default=str
        )

        st.download_button(
            "DOWNLOAD ANALYSIS REPORT",
            data=report_json,
            file_name="threatx_analysis_report.json",
            mime="application/json"
        )


# ==================================================
# 15. VERIFICATION AND XAI
# ==================================================

elif page == "VERIFICATION_XAI":

    show_back_to_dashboard()

    show_page_header(
        "ANALYSIS / MODEL EXPLAINABILITY",
        "VERIFICATION & EXPLAINABLE AI",
        "Understand the model's prediction and examine the consistency of the analysis."
    )

    st.divider()

    result = st.session_state.analysis_result

    if result is None:

        show_pending_message()

    else:

        verification = result.get(
            "verification",
            {}
        )

        if not isinstance(verification, dict):
            verification = {}

        st.subheader("MODEL VERIFICATION")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "VERIFICATION STATUS",
                str(
                    verification.get(
                        "status",
                        "UNAVAILABLE"
                    )
                ).upper()
            )

        with col2:

            confidence = verification.get("confidence")

            if confidence is not None:

                st.metric(
                    "PREDICTION CONFIDENCE",
                    f"{confidence}%"
                )

            else:

                st.metric(
                    "PREDICTION CONFIDENCE",
                    "UNAVAILABLE"
                )

        st.divider()

        st.subheader("SELF-VERIFICATION RESULTS")

        st.write(
            verification.get(
                "explanation",
                "Verification details have not been provided."
            )
        )

        st.divider()

        st.subheader("FEATURE IMPORTANCE")

        feature_importance = result.get(
            "feature_importance",
            {}
        )

        if (
            isinstance(feature_importance, dict)
            and feature_importance
        ):

            feature_df = pd.DataFrame(
                list(feature_importance.items()),
                columns=["FEATURE", "IMPORTANCE"]
            )

            st.bar_chart(
                feature_df,
                x="FEATURE",
                y="IMPORTANCE"
            )

        else:

            st.info(
                "Feature importance will appear when the "
                "XAI module returns its results."
            )

        st.divider()

        st.subheader("AI-GENERATED EXPLANATION")

        st.write(
            result.get(
                "ai_explanation",
                "No AI explanation is available."
            )
        )


# ==================================================
# 16. ABOUT THREATX
# ==================================================

elif page == "ABOUT_THREATX":

    show_back_to_dashboard()

    show_page_header(
        "PROJECT INFORMATION",
        "ABOUT THREATX",
        "Hybrid Quantum-AI Cyber Threat Detection and Self-Verification System"
    )

    st.write(
        "THREATX is a cybersecurity analysis platform designed "
        "to identify potential threats using machine learning, "
        "quantum machine learning, AI-based contextual analysis "
        "and self-verification."
    )

    st.divider()

    st.header("PROJECT OBJECTIVES")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.subheader("THREAT DETECTION")

            st.write(
                "Identify potentially suspicious patterns in "
                "URLs, documents and authentication logs."
            )

        with st.container(border=True):

            st.subheader("AI-BASED ANALYSIS")

            st.write(
                "Generate contextual explanations of analysis results."
            )

    with col2:

        with st.container(border=True):

            st.subheader("SELF-VERIFICATION")

            st.write(
                "Check the consistency of the generated analysis."
            )

        with st.container(border=True):

            st.subheader("EXPLAINABLE AI")

            st.write(
                "Present information about factors contributing "
                "to model predictions."
            )

    st.divider()

    st.header("TECHNOLOGIES USED")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("FRONTEND")

        st.write("- Python")
        st.write("- Streamlit")
        st.write("- HTML")
        st.write("- CSS")

        st.subheader("BACKEND")

        st.write("- Python")
        st.write("- PyMuPDF")
        st.write("- Pandas")

    with col2:

        st.subheader("MACHINE LEARNING")

        st.write("- Scikit-learn")
        st.write("- Qiskit")

        st.subheader("ARTIFICIAL INTELLIGENCE")

        st.write("- Gemini API")
        st.write("- Explainable AI")
        st.write("- Self-Verification")

    st.divider()

    st.header("HOW THREATX WORKS")

    workflow = [
        "The user submits a URL, document or login log.",
        "The backend processes the submitted information.",
        "The detection models analyse the input.",
        "The AI module generates contextual explanations.",
        "The verification module checks the analysis.",
        "The frontend displays the returned results."
    ]

    for index, step in enumerate(workflow, start=1):

        st.write(f"**{index}.** {step}")

    st.divider()

    st.caption(
        "THREATX | HYBRID QUANTUM-AI CYBER THREAT DETECTION"
    )


# ==================================================
# 17. INVALID PAGE FALLBACK
# ==================================================

else:

    st.warning("PAGE NOT FOUND.")

    if st.button("RETURN TO DASHBOARD"):

        navigate_to("DASHBOARD")
