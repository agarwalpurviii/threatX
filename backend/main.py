"""Entry point for callers submitting raw input."""

from backend.file_reader import read_auth_csv, read_pdf, read_text, validate_url
from backend.pipeline import run_pipeline

FILE_READERS = {"pdf": read_pdf, "txt": read_text, "auth_csv": read_auth_csv}


def analyze_input(input_type: str, content: str | bytes) -> dict:
    """Validate a URL string or upload bytes and return a threat report."""
    if input_type == "url":
        if not isinstance(content, str):
            raise ValueError("Provide the URL as text.")
        data = {"url": validate_url(content)}
    else:
        if input_type not in FILE_READERS:
            raise ValueError("Choose a URL, PDF, TXT or authentication CSV.")
        if not isinstance(content, bytes) or not content:
            raise ValueError("Upload a nonempty file.")
        data = FILE_READERS[input_type](content)
    return run_pipeline(input_type, data)
