import os
from dotenv import load_dotenv

if os.getenv("PYTHON_DOTENV_DISABLED") != "1":
    load_dotenv(override=True)


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
);

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen3:4b"
)

CROSS_ENCODER_MODEL = os.getenv(
    "CROSS_ENCODER",
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

ABSTENTION_MESSAGE = (
    "I couldn't find sufficient information in the available documents."
)


def _clean_api_key(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip().strip("\ufeff")
    return cleaned or None


HR_API_KEY = _clean_api_key(os.getenv("HR_API_KEY"))
FINANCE_API_KEY = _clean_api_key(os.getenv("FINANCE_API_KEY"))
GENERAL_API_KEY = _clean_api_key(os.getenv("GENERAL_API_KEY")) or _clean_api_key(
    os.getenv("ENGINEERING_API_KEY")
)