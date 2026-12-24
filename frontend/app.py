
from pathlib import Path
import streamlit as st

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CyberGuard",
    page_icon="🛡️",
    layout="wide"
)

# Demo values - replace with actual ML model outputs later
RISK_SCORE = 82
THREAT_LEVEL = "High"
INDICATORS = 12


# =========================================================
# 2. LOAD CUSTOM CSS
# =========================================================

def load_css():
    css_file = Path(__file__).parent / "styles.css"

    if css_file.exists():
        try:
            css_content = css_file.read_text(encoding="utf-8")

            st.markdown(
                f"<style>{css_content}</style>",
                unsafe_allow_html=True
            )

        except OSError as error:
            st.warning(f"Could not load CSS: {error}")

    else:
        st.warning("styles.css file not found.")


load_css()


# =========================================================
# 3. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.title("CyberGuard")
st.sidebar.write("Navigation")

page = st.sidebar.radio(
    "Select a page",
    [
        "Home",
        "Upload Document",
        "Threat Analysis",
        "Verification & XAI",
        "About"
    ]
)


# =========================================================
# 4. HOME PAGE
# =========================================================

if page == "Home":

    st.title("🛡️ Cyber Threat Analysis Platform")

    st.subheader("AI-Powered Cybersecurity Analysis")

    st.write(
        "Welcome to our intelligent platform "
        "for analysing potential cybersecurity threats."
    )

    st.divider()

    st.header("About Our Platform")

    st.write(
        "Our platform combines Machine Learning, "
        "Artificial Intelligence and Explainable AI "
        "to analyse cybersecurity information."
    )

    st.header("Our Features")

    # Dashboard Cards

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            f"""
            <div class="custom-card">
                <div class="card-heading">
                     Risk Score
                </div>

                <div class="card-value">
                    {RISK_SCORE}/100
                </div>

                <div class="card-description">
                    Overall risk assessment
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="custom-card">
                <div class="card-heading">
                    Threat Level
                </div>

                <div class="card-value">
                    {THREAT_LEVEL}
                </div>

                <div class="card-description">
                    Predicted classification
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            f"""
            <div class="custom-card">
                <div class="card-heading">
                    Threat Indicators
                </div>

                <div class="card-value">
                    {INDICATORS}
                </div>

                <div class="card-description">
                    Detected indicators
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.caption(
        "Note: These are sample values, not actual model predictions."
    )


# =========================================================
# 5. UPLOAD DOCUMENT PAGE
# =========================================================

elif page == "Upload Document":

    st.title("Upload Your Document")

    st.write(
        "Upload a cybersecurity document "
        "to begin the threat analysis process."
    )

    st.divider()

    st.subheader("Select Your Document")

    st.write("Supported formats: PDF and TXT")

    st.caption("Maximum file size: 10 MB")

    # File uploader

    uploaded_file = st.file_uploader(
        "Choose your document",
        type=["pdf", "txt"],
        key="cyber_document"
    )

    if uploaded_file is not None:

        max_size = 10 * 1024 * 1024

        # File size validation

        if uploaded_file.size > max_size:

            st.error(
                "File is too large! Please upload "
                "a file smaller than or equal to 10 MB."
            )

        else:

            st.success("Document uploaded successfully!")

            st.divider()

            # File information

            st.subheader("Uploaded Document Details")

            col1, col2 = st.columns(2)

            with col1:

                st.write("**File Name:**")

                st.write(uploaded_file.name)

            with col2:

                st.write("**File Size:**")

                st.write(
                    f"{uploaded_file.size / 1024:.2f} KB"
                )

            st.write(
                "**File Type:**",
                uploaded_file.type or "Unknown"
            )

            st.divider()

            # TXT Preview

            if uploaded_file.name.lower().endswith(".txt"):

                st.subheader("Document Preview")

                text_content = uploaded_file.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                st.text_area(
                    "File Content",
                    text_content,
                    height=200,
                    disabled=True
                )

            # PDF Information

            elif uploaded_file.name.lower().endswith(".pdf"):

                st.info(
                    "PDF uploaded successfully. "
                    "Text extraction will be handled "
                    "by the backend."
                )

            st.divider()

            # Analyse button

            if st.button(
                "Analyse Document",
                type="primary",
                use_container_width=True
            ):

                st.session_state["uploaded_document_name"] = (
                    uploaded_file.name
                )

                st.session_state["analysis_requested"] = True

                st.success(
                    "Document is ready to be sent "
                    "to the backend for processing!"
                )

                st.info(
                    "Actual document analysis will begin "
                    "after backend integration."
                )


# =========================================================
# 6. THREAT ANALYSIS PAGE
# =========================================================

elif page == "Threat Analysis":

    st.title("Threat Analysis Dashboard")

    st.write(
        "View the cybersecurity analysis results "
        "and understand the detected threats."
    )

    st.divider()

    # Demo data

    risk_score = RISK_SCORE
    threat_level = THREAT_LEVEL
    indicators = INDICATORS

    # Section 1: Summary Cards

    st.subheader("Analysis Summary")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            label="Risk Score",
            value=f"{risk_score}/100"
        )

    with col2:

        st.metric(
            label="Threat Level",
            value=threat_level
        )

    with col3:

        st.metric(
            label="Threat Indicators",
            value=indicators
        )

    st.divider()

    # Section 2: Risk Assessment

    st.subheader("Risk Assessment")

    st.write("Overall Risk Score")

    # Progress value must be between 0 and 1

    st.progress(risk_score / 100)

    st.warning(
        "High Risk: This is an illustrative "
        "dashboard result, not a real prediction."
    )

    st.divider()

    # Section 3: Threat Distribution

    st.subheader("Threat Indicator Distribution")

    threat_data = {
        "Threat Category": [
            "Suspicious Activity",
            "Unusual Access",
            "Other Indicators"
        ],

        "Count": [5, 4, 3]
    }

    st.bar_chart(
        threat_data,
        x="Threat Category",
        y="Count"
    )

    st.divider()

    # Section 4: AI Explanation

    st.subheader("AI Analysis Summary")

    st.info(
        "This section will display the analysis "
        "generated by the Gemini AI module."
    )

    with st.expander("View Detailed Analysis"):

        st.write(
            "Detailed cybersecurity observations "
            "will appear here after backend integration."
        )

    st.divider()

    # Section 5: Final Status

    st.subheader("Analysis Status")

    st.success("Demo dashboard loaded successfully!")

    st.caption(
        "Note: Current values are sample data. "
        "Actual results will be provided by the backend."
    )


# =========================================================
# 7. VERIFICATION & EXPLAINABLE AI PAGE
# =========================================================

elif page == "Verification & XAI":

    st.title("Verification & Explainable AI")

    st.write(
        "Understand how the model makes predictions "
        "and examine the verification results."
    )

    st.divider()

    # Section 1: Model Verification

    st.header("Model Verification")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            label="Verification Status",
            value="Passed"
        )

    with col2:

        st.metric(
            label="Prediction Confidence",
            value="92%"
        )

    st.success(
        "Demo verification status: Passed"
    )

    st.divider()

    # Section 2: Prediction Details

    st.header("Prediction Details")

    st.write("Predicted Threat Category")

    st.warning("High Risk - Sample Prediction")

    st.write(
        "The model has identified patterns "
        "that may indicate suspicious activity."
    )

    st.divider()

    # Section 3: Feature Importance

    st.header("Explainable AI - Feature Importance")

    st.write(
        "The following chart illustrates how "
        "different features may contribute "
        "to a model prediction."
    )

    feature_data = {

        "Feature": [
            "Network Activity",
            "Access Pattern",
            "Traffic Volume",
            "Other Features"
        ],

        "Importance": [85, 70, 55, 30]

    }

    st.bar_chart(
        feature_data,
        x="Feature",
        y="Importance"
    )

    st.caption(
        "These are illustrative values, not "
        "actual explanations from your model."
    )

    st.divider()

    # Section 4: AI Explanation

    st.header("AI-Generated Explanation")

    with st.expander(
        "View Why the Model Made This Prediction",
        expanded=True
    ):

        st.write(
            "The sample prediction is based on "
            "multiple input features."
        )

        st.write(
            "Network activity and access patterns "
            "are shown as illustrative contributing factors."
        )

    st.divider()

    # Section 5: Self Verification

    st.header("Self-Verification Results")

    st.info(
        "This section will display the consistency "
        "checks and verification results from "
        "the self-verification module."
    )

    st.divider()

    st.caption(
        "Note: All displayed values are sample data. "
        "Actual model outputs will be integrated later."
    )


# =========================================================
# 8. ABOUT PAGE
# =========================================================

elif page == "About":

    st.title("About CyberGuard")

    st.subheader(
        "AI-Powered Cyber Threat Analysis Platform"
    )

    st.write(
        "CyberGuard is an intelligent cybersecurity "
        "analysis platform that combines Machine Learning, "
        "Artificial Intelligence and Explainable AI "
        "to identify and understand potential cyber threats."
    )

    st.divider()

    # Project Overview

    st.header("Who We Are")

    st.write(
        "Our project aims to make cybersecurity analysis "
        "more accessible and understandable by providing "
        "a centralised platform for analysing cybersecurity "
        "information and presenting meaningful results."
    )

    st.divider()

    # Objectives

    st.header("Our Objectives")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            " Threat Detection\n\n"
            "Identify potential cybersecurity threats."
        )

        st.info(
            " AI Analysis\n\n"
            "Generate meaningful explanations using AI."
        )

    with col2:

        st.info(
            "Verification\n\n"
            "Evaluate the consistency of analysis results."
        )

        st.info(
            "Visualisation\n\n"
            "Display results through dashboards and charts."
        )

    st.divider()

    # Technologies

    st.header("Technologies Used")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Frontend")

        st.write("• Python")
        st.write("• Streamlit")
        st.write("• HTML")
        st.write("• CSS")

        st.subheader("Backend")

        st.write("• Python")
        st.write("• PyMuPDF")
        st.write("• Pandas")

    with col2:

        st.subheader("Machine Learning")

        st.write("• Scikit-learn")
        st.write("• Qiskit")

        st.subheader("Artificial Intelligence")

        st.write("• Gemini API")
        st.write("• Explainable AI")
        st.write("• Self-Verification")

    st.divider()

    # Working Process

    st.header("How Our System Works")

    st.write("1. User uploads a cybersecurity document.")

    st.write("2. Backend extracts and processes the information.")

    st.write("3. Machine Learning model analyses the input.")

    st.write("4. AI generates contextual explanations.")

    st.write("5. Verification module evaluates the results.")

    st.write("6. Frontend displays the analysis.")

    st.divider()

    # Footer

    st.caption(
        "CyberGuard | AI-Powered Cyber Threat Analysis"
    )

    st.caption(
        "Developed as a Software Engineering Project."
    )
