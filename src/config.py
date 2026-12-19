
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)
GROQ_BASE_URL = os.getenv(
    "GROQ_BASE_URL",
    "https://api.groq.com/openai/v1"
)


def validate_config():
    """Check whether required configuration exists."""

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. Check your .env file."
        )

    if not GROQ_MODEL:
        raise ValueError("GROQ_MODEL is missing.")

    if not GROQ_BASE_URL:
        raise ValueError("GROQ_BASE_URL is missing.")
