"""Run with python -m streamlit run frontend/app.py from the project root."""

from pathlib import Path

import streamlit as st

from backend.main import analyze_input
from frontend.dashboard import show_report


def submit(input_type: str, content: str | bytes) -> None:
    """Parse input and show a report or a validation message."""
    try:
        report = analyze_input(input_type, content)
    except ValueError as error:
        st.error(str(error))
        return
    show_report(report)


def main() -> None:
    """Render the THREATX homepage and its three input forms."""
    st.set_page_config(page_title="THREATX")
    st.html(Path(__file__).with_name("styles.css"))
    st.title("THREATX")
    st.caption("Phishing and authentication threat detection")
    st.info("You can validate inputs now. Threat analysis and verification are in development.")

    url_tab, document_tab, logs_tab = st.tabs(["URL", "Document", "Authentication CSV"])

    with url_tab, st.form("url"):
        url = st.text_input("HTTP or HTTPS URL", placeholder="https://www.example.com/")
        if st.form_submit_button("Check URL"):
            submit("url", url)

    with document_tab, st.form("document"):
        document = st.file_uploader("Upload a PDF or UTF-8 TXT file", type=["pdf", "txt"])
        if st.form_submit_button("Check document"):
            if document is None:
                st.error("Choose a PDF or TXT file.")
            else:
                input_type = Path(document.name).suffix.lower().removeprefix(".")
                submit(input_type, document.getvalue())

    with logs_tab, st.form("auth"):
        logs = st.file_uploader("Upload an authentication CSV", type=["csv"])
        if st.form_submit_button("Check CSV"):
            if logs is None:
                st.error("Choose an authentication CSV file.")
            else:
                submit("auth_csv", logs.getvalue())


if __name__ == "__main__":
    main()
