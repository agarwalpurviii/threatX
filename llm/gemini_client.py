"""Gemini configuration and future API client interface."""

import os
from pathlib import Path

from dotenv import load_dotenv


def get_gemini_config():
    """Read credentials and model settings from the environment or local .env."""
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    return {
        "api_key": os.getenv("GEMINI_API_KEY"),
        "model": os.getenv("GEMINI_MODEL"),
    }


def create_client():
    """Create a Gemini client from local configuration once integration is ready."""
    raise NotImplementedError("Gemini client integration is pending.")
