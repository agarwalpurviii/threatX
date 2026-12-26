
from pathlib import Path
from datetime import datetime
import json
import io

import pandas as pd
import streamlit as st


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="THREATX",
    layout="wide"
)


# --------------------------------------------------
# 2. LOAD CSS
# --------------------------------------------------

def load_css():
    css_file = Path(__file__).parent / "styles.css"

    if css_file.exists():
        with open(css_file, encoding="utf-8") as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )
    else:
        st.warning("styles.css was not found.")


load_css()


# --------------------------------------------------
# 3. SESSION STATE
# --------------------------------------------------

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "pending_request" not in st.session_state:
    st.session_state.pending_request = None

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def record_request(scan_type, file_or_input):
    """Store a submitted scan request for later backend integration."""

    request = {
        "scan_type": scan_type,
        "input": file_or_input,
        "submitted_at": datetime.now().strftime("%d-%m-%Y %H:%M"),
        "status": "Awaiting backend integration"
    }

    st.session_state.pending_request = request

    st.session_state.scan_history.insert(
        0,
        {
            "Scan Type": scan_type,
            "Input": file_or_input,
            "Date": request["submitted_at"],
            "Status": request["status"]
        }
    )

    st.success("Your request has been saved by the frontend.")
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
    """Display the summary returned by the backend."""

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Risk Score",
            f"{result.get('risk_score', 'N/A')}/100"
        )

    with col2:
        st.metric(
            "Threat Level",
            result.get("threat_level", "Unavailable")
        )

    with col3:
        st.metric(
            "Threat Indicators",
            result.get("indicators", "N/A")
        )


# --------------------------------------------------
# 5. SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("THREATX")
st.sidebar.caption("Hybrid Quantum-AI Cyber Threat Detection")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "URL Scanner",
        "Document Scanner",
        "Login Log Scanner",
        "Threat Analysis",
        "Verification & XAI",
        "About THREATX"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Cybersecurity Analysis Platform")


# ==================================================
# 6. DASHBOARD PAGE
# ==================================================

if page == "Dashboard":

    st.caption("SECURITY ANALYTICS / OVERVIEW")
    st.title("THREATX")
    st.write("Cyber threat detection and analysis workspace.")
    st.subheader("Hybrid Quantum-AI Cyber Threat Detection")

    st.write(
        "Welcome to THREATX. Analyse URLs, documents and "
        "authentication logs through one centralised platform."
    )

    st.divider()

    # Dashboard statistics

    total_scans = len(st.session_state.scan_history)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="custom-card">
                <div class="card-heading"> Total Scan Requests</div>
                <div class="card-value">{total_scans}</div>
                <div class="card-description">Requests submitted in this session</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="custom-card">
                <div class="card-heading"> Detection System</div>
                <div class="card-value">QML + AI</div>
                <div class="card-description">Hybrid analysis architecture</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="custom-card">
                <div class="card-heading"> Verification</div>
                <div class="card-value">XAI</div>
                <div class="card-description">Explainability and self-verification</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.header("Available Scanners")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("URL Scanner")
        st.write("Submit a URL for suspicious-link analysis.")

    with col2:
        st.subheader("Document Scanner")
        st.write("Upload PDF or TXT documents for analysis.")

    with col3:
        st.subheader("Login Log Scanner")
        st.write("Upload CSV authentication logs for analysis.")

    st.divider()

    st.header("Recent Scan Activity")

    if st.session_state.scan_history:

        st.dataframe(
            pd.DataFrame(st.session_state.scan_history),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No scan requests have been submitted yet.")


# ==================================================
# 7. URL SCANNER
# ==================================================

elif page == "URL Scanner":

    st.title("URL Scanner")

    st.write(
        "Submit a URL for analysis by the THREATX detection pipeline."
    )

    st.divider()

    with st.form("url_scan_form"):

        url = st.text_input(
            "Enter URL",
            placeholder="https://example.com"
        )

        submitted = st.form_submit_button(
            "Analyse URL",
            type="primary",
            use_container_width=True
        )

    if submitted:

        if not url.strip():

            st.error("Please enter a URL.")

        elif not (
            url.strip().lower().startswith("http://")
            or url.strip().lower().startswith("https://")
        ):

            st.error("Enter a valid URL beginning with http:// or https://.")

        else:

            record_request(
                "URL Scan",
                url.strip()
            )

    st.divider()

    st.caption(
        "Safety note: Submitting a URL here does not open or visit "
        "the website. The backend will handle analysis."
    )


# ==================================================
# 8. DOCUMENT SCANNER
# ==================================================

elif page == "Document Scanner":

    st.title("Document Scanner")

    st.write(
        "Upload a PDF or TXT document for cybersecurity analysis."
    )

    st.divider()

    st.subheader("Upload Your Document")

    uploaded_file = st.file_uploader(
        "Choose a PDF or TXT file",
        type=["pdf", "txt"],
        key="document_upload"
    )

    if uploaded_file is not None:

        max_size = 10 * 1024 * 1024

        if uploaded_file.size > max_size:

            st.error("File size exceeds the 10 MB limit.")

        else:

            st.success("Document uploaded successfully!")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**File name:**")
                st.write(uploaded_file.name)

            with col2:
                st.write("**File size:**")
                st.write(f"{uploaded_file.size / 1024:.2f} KB")

            st.write("**File type:**", uploaded_file.type)

            # Preview TXT files

            if uploaded_file.name.lower().endswith(".txt"):

                st.subheader("Document Preview")

                document_text = uploaded_file.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                st.text_area(
                    "Text content",
                    document_text,
                    height=200,
                    disabled=True
                )

            # Submit document

            if st.button(
                "Analyse Document",
                type="primary",
                use_container_width=True
            ):

                record_request(
                    "Document Scan",
                    uploaded_file.name
                )

                # Keep the file bytes available for later integration.
                st.session_state.pending_request["file_bytes"] = (
                    uploaded_file.getvalue()
                )


# ==================================================
# 9. LOGIN LOG SCANNER
# ==================================================

elif page == "Login Log Scanner":

    st.title("Login Log Scanner")

    st.write(
        "Upload a CSV file containing authentication logs "
        "for suspicious login activity analysis."
    )

    st.divider()

    st.subheader("Upload Login Logs")

    st.caption(
        "Upload only logs you are authorised to analyse. "
        "Remove passwords, tokens and unnecessary personal information."
    )

    log_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],
        key="login_log_upload"
    )

    if log_file is not None:

        try:

            log_data = pd.read_csv(
                io.BytesIO(log_file.getvalue())
            )

            st.success("CSV file uploaded successfully!")

            st.subheader("File Information")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Rows", len(log_data))

            with col2:
                st.metric("Total Columns", len(log_data.columns))

            st.subheader("CSV Preview")

            st.dataframe(
                log_data.head(5),
                use_container_width=True
            )

            st.subheader("Available Columns")

            st.write(", ".join(map(str, log_data.columns)))

            if st.button(
                "🔍 Analyse Login Logs",
                type="primary",
                use_container_width=True
            ):

                record_request(
                    "Login Log Scan",
                    log_file.name
                )

                st.session_state.pending_request["file_bytes"] = (
                    log_file.getvalue()
                )

        except Exception:

            st.error(
                "Unable to read this CSV file. "
                "Please check that the file is valid."
            )


# ==================================================
# 10. THREAT ANALYSIS PAGE
# ==================================================

elif page == "Threat Analysis":

    st.title("Threat Analysis")

    st.write(
        "View the threat detection results generated by the "
        "THREATX analysis pipeline."
    )

    st.divider()

    result = st.session_state.analysis_result

    if result is None:

        show_pending_message()

    else:

        st.subheader("Analysis Summary")

        show_result_cards(result)

        st.divider()

        st.subheader("Risk Assessment")

        risk_score = result.get("risk_score")

        if isinstance(risk_score, (int, float)):

            st.write(f"Overall Risk Score: {risk_score}/100")

            st.progress(
                max(0, min(100, int(risk_score)))
            )

        else:
            st.write("Risk score is unavailable.")

        st.divider()

        st.subheader("AI Analysis Summary")

        st.write(
            result.get(
                "ai_explanation",
                "No AI explanation is available."
            )
        )

        st.divider()

        st.subheader("Detected Indicators")

        indicators_data = result.get("detected_indicators", [])

        if indicators_data:
            st.write(indicators_data)
        else:
            st.info("No indicator details were returned.")

        # Download report

        report_json = json.dumps(result, indent=4, default=str)

        st.download_button(
            "⬇️ Download Analysis Report",
            data=report_json,
            file_name="threatx_analysis_report.json",
            mime="application/json"
        )


# ==================================================
# 11. VERIFICATION AND XAI PAGE
# ==================================================

elif page == "Verification & XAI":

    st.title("Verification & Explainable AI")

    st.write(
        "Understand the model's prediction and examine "
        "the consistency of the analysis."
    )

    st.divider()

    result = st.session_state.analysis_result

    if result is None:

        show_pending_message()

    else:

        verification = result.get("verification", {})

        st.subheader("Model Verification")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Verification Status",
                verification.get("status", "Unavailable")
            )

        with col2:

            confidence = verification.get("confidence")

            if confidence is not None:
                st.metric(
                    "Prediction Confidence",
                    f"{confidence}%"
                )
            else:
                st.metric(
                    "Prediction Confidence",
                    "Unavailable"
                )

        st.divider()

        st.subheader("Self-Verification Results")

        st.write(
            verification.get(
                "explanation",
                "Verification details have not been provided."
            )
        )

        st.divider()

        st.subheader("Feature Importance")

        feature_importance = result.get("feature_importance", {})

        if feature_importance:

            feature_df = pd.DataFrame(
                list(feature_importance.items()),
                columns=["Feature", "Importance"]
            )

            st.bar_chart(
                feature_df,
                x="Feature",
                y="Importance"
            )

        else:

            st.info(
                "Feature importance will appear when the "
                "XAI module returns its results."
            )

        st.divider()

        st.subheader("AI-Generated Explanation")

        st.write(
            result.get(
                "ai_explanation",
                "No AI explanation is available."
            )
        )


# ==================================================
# 12. ABOUT PAGE
# ==================================================

elif page == "About THREATX":

    st.title("About THREATX")

    st.subheader(
        "Hybrid Quantum-AI Cyber Threat Detection and "
        "Self-Verification System"
    )

    st.write(
        "THREATX is a cybersecurity analysis platform designed "
        "to identify potential threats using machine learning, "
        "quantum machine learning, AI-based contextual analysis "
        "and self-verification."
    )

    st.divider()

    st.header("Project Objectives")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "**Threat Detection**\n\n"
            "Identify potentially suspicious patterns in "
            "URLs, documents and authentication logs."
        )

        st.info(
            "**AI-Based Analysis**\n\n"
            "Generate contextual explanations of analysis results."
        )

    with col2:

        st.info(
            "**Self-Verification**\n\n"
            "Check the consistency of the generated analysis."
        )

        st.info(
            "**Explainable AI**\n\n"
            "Present information about factors contributing "
            "to model predictions."
        )

    st.divider()

    st.header("Technologies Used")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Frontend")
        st.write("- Python")
        st.write("- Streamlit")
        st.write("- HTML")
        st.write("- CSS")

        st.subheader("Backend")
        st.write("- Python")
        st.write("- PyMuPDF")
        st.write("- Pandas")

    with col2:

        st.subheader("Machine Learning")
        st.write("- Scikit-learn")
        st.write("- Qiskit")

        st.subheader("Artificial Intelligence")
        st.write("- Gemini API")
        st.write("- Explainable AI")
        st.write("- Self-Verification")

    st.divider()

    st.header("How THREATX Works")

    st.write("1. The user submits a URL, document or login log.")
    st.write("2. The backend processes the submitted information.")
    st.write("3. The detection models analyse the input.")
    st.write("4. The AI module generates contextual explanations.")
    st.write("5. The verification module checks the analysis.")
    st.write("6. The frontend displays the returned results.")

    st.divider()

    st.caption(
        "THREATX | Hybrid Quantum-AI Cyber Threat Detection"
    )

    st.caption(
        "Developed as a Software Engineering Project."
    )
