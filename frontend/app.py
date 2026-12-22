from pathlib import Path
import streamlit as st

# Load custom CSS
# 1. Website configuration
st.set_page_config(
    page_title="CyberGuard",
    page_icon="🛡️",
    layout="wide"
)
def load_css():

    css_file = Path(__file__).parent / "styles.css"

    with open(css_file, encoding="utf-8") as f:

        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

# 2. Website navigation
st.sidebar.title("🛡️ CyberGuard")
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

# 3. Home page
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

    
# Custom Dashboard Cards

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="card-heading">
                📊 Risk Score
            </div>

            <div class="card-value">
                {risk_score}/100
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
                🛡️ Threat Level
            </div>

            <div class="card-value">
                {threat_level}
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
                🔍 Threat Indicators
            </div>

            <div class="card-value">
                {indicators}
            </div>

            <div class="card-description">
                Detected indicators
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )



# 4. Upload page

# Upload Document Page
    elif page == "Upload Document":

    st.title("📁 Upload Your Document")

    st.write(
        "Upload a cybersecurity document "
        "to begin the threat analysis process."
    )

    st.divider()

    # Instructions
    st.subheader("Select Your Document")

    st.write(
        "Supported formats: PDF and TXT"
    )

    st.caption("Maximum file size: 10 MB")

    # File uploader
    uploaded_file = st.file_uploader(
        "Choose your document",
        type=["pdf", "txt"],
        key="cyber_document"
    )

    # Check whether a file is uploaded
    if uploaded_file is not None:

        # File size validation
        max_size = 10 * 1024 * 1024

        if uploaded_file.size > max_size:

            st.error(
                "File is too large! Please upload "
                "a file smaller than 10 MB."
            )

        else:

            st.success("Document uploaded successfully!")

            st.divider()

            # Display file information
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

            st.write("**File Type:**", uploaded_file.type)

            st.divider()

            # Preview TXT files
            if uploaded_file.name.lower().endswith(".txt"):

                st.subheader("Document Preview")

                text = uploaded_file.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                st.text_area(
                    "File Content",
                    text,
                    height=200,
                    disabled=True
                )

            # Analyse button
            st.divider()

            if st.button(
                "🔍 Analyse Document",
                type="primary",
                use_container_width=True
            ):

                st.success(
                    "Document is ready to be sent "
                    "to the backend for processing!"
                )


# 5. Threat analysis page

# Threat Analysis Page
elif page == "Threat Analysis":

    st.title("🔍 Threat Analysis Dashboard")

    st.write(
        "View the cybersecurity analysis results "
        "and understand the detected threats."
    )

    st.divider()

    # Demo data
    # These values will later come from the ML model

    risk_score = 82
    threat_level = "High"
    indicators = 12

    # Section 1: Summary cards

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

    # Section 2: Risk assessment

    st.subheader("Risk Assessment")

    st.write("Overall Risk Score")

    st.progress(risk_score)

    st.warning(
        "High Risk: This is an illustrative "
        "dashboard result, not a real prediction."
    )

    st.divider()

    # Section 3: Threat distribution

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

    # Section 4: AI explanation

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

    # Section 5: Final status

    st.subheader("Analysis Status")

    st.success("Demo dashboard loaded successfully!")

    st.caption(
        "Note: Current values are sample data. "
        "Actual results will be provided by the backend."
    )



# 6. Verification page

# Verification and Explainable AI Page

elif page == "Verification & XAI":

    st.title("🛡️ Verification & Explainable AI")

    st.write(
        "Understand how the model makes predictions "
        "and examine the verification results."
    )

    st.divider()

    # Section 1: Model verification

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

    # Section 2: Prediction details

    st.header("Prediction Details")

    st.write("Predicted Threat Category")

    st.warning("High Risk - Sample Prediction")

    st.write(
        "The model has identified patterns "
        "that may indicate suspicious activity."
    )

    st.divider()

    # Section 3: Feature importance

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

    # Section 4: AI explanation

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

    # Section 5: Self verification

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



# 7. About page

# About Page

elif page == "About":

    st.title("🛡️ About CyberGuard")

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

    # Project overview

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
            "🔍 Threat Detection\n\n"
            "Identify potential cybersecurity threats."
        )

        st.info(
            "🧠 AI Analysis\n\n"
            "Generate meaningful explanations using AI."
        )

    with col2:

        st.info(
            "🛡️ Verification\n\n"
            "Evaluate the consistency of analysis results."
        )

        st.info(
            "📊 Visualisation\n\n"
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

    # Working process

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
    
