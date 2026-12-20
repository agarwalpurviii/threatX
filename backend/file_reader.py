"""Validate and parse THREATX inputs locally."""

import csv
import io
import re
from urllib.parse import urlsplit

import pymupdf

AUTH_COLUMNS = ("timestamp", "account", "source_ip", "outcome")
URL_PATTERN = re.compile(r"""https?://[^\s<>"']+""", re.IGNORECASE)


def validate_url(value):
    """Return a syntactically valid HTTP(S) URL without visiting it."""
    url = value.strip()
    try:
        if any(character.isspace() or ord(character) < 32 for character in url):
            raise ValueError
        parts = urlsplit(url)
        if (
            parts.scheme not in {"http", "https"}
            or not parts.hostname
            or parts.username is not None
            or parts.port == 0
        ):
            raise ValueError
    except ValueError:
        raise ValueError("Enter a valid HTTP or HTTPS URL without credentials.") from None
    return url


def extract_urls(text):
    """Extract unique, visible HTTP(S) URLs in source order."""
    urls = []
    for match in URL_PATTERN.finditer(text):
        candidate = match.group().rstrip(".,;:!?)]}")
        try:
            urls.append(validate_url(candidate))
        except ValueError:
            continue
    return list(dict.fromkeys(urls))


def read_pdf(content):
    """Extract text and visible URLs from a non-encrypted PDF."""
    try:
        with pymupdf.open(stream=content, filetype="pdf") as pdf:
            if not pdf.is_pdf:
                raise ValueError("Upload a PDF file.")
            if pdf.needs_pass:
                raise ValueError("Upload a PDF that does not require a password.")
            text = "\n".join(page.get_text() for page in pdf)
    except (pymupdf.FileDataError, RuntimeError):
        raise ValueError("The PDF could not be read.") from None
    if not text.strip():
        raise ValueError("The PDF has no extractable text. Scanned PDFs require OCR.")
    return {"text": text, "urls": extract_urls(text)}


def read_text(content):
    """Decode a UTF-8 plain text file and extract visible URLs."""
    text = decode_utf8(content)
    if not text.strip():
        raise ValueError("The text file is empty.")
    return {"text": text, "urls": extract_urls(text)}


def read_auth_csv(content):
    """Parse authentication rows with the required headers and nonblank fields."""
    text = decode_utf8(content)
    try:
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        columns = reader.fieldnames or []
        if not set(AUTH_COLUMNS).issubset(columns) or len(columns) != len(set(columns)):
            raise ValueError("Use the timestamp, account, source_ip and outcome headers.")
        rows = []
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV line {reader.line_num} has the wrong number of fields.")
            if any(not row[column].strip() for column in AUTH_COLUMNS):
                raise ValueError(f"CSV line {reader.line_num} has a blank required field.")
            rows.append({column: row[column].strip() for column in AUTH_COLUMNS})
    except csv.Error:
        raise ValueError("The authentication CSV is malformed.") from None
    if not rows:
        raise ValueError("The authentication CSV must contain at least one record.")
    return {"records": rows}


def decode_utf8(content):
    """Read UTF-8 upload bytes, accepting a byte-order mark."""
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("Save the file as UTF-8 and upload it again.") from None
