import secrets
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from src.config import (
    HR_API_KEY,
    FINANCE_API_KEY,
    GENERAL_API_KEY
)

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def _build_api_keys() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for key, team in [
        (HR_API_KEY, "hr"),
        (FINANCE_API_KEY, "finance"),
        (GENERAL_API_KEY, "general"),
    ]:
        if key:
            mapping[key] = team

    # Demo UX: Gradio/password fields sometimes drop a leading "_" on paste.
    if GENERAL_API_KEY and GENERAL_API_KEY.startswith("_"):
        without_prefix = GENERAL_API_KEY[1:]
        if without_prefix and without_prefix not in mapping:
            mapping[without_prefix] = "general"

    return mapping


API_KEYS = _build_api_keys()


def resolve_employee_team(api_key: str | None) -> str:
    """Validate an API key and return its associated team."""

    if not api_key:
        raise ValueError("Unauthorized")

    candidate = api_key.strip()

    for stored_key, team in API_KEYS.items():
        if secrets.compare_digest(candidate, stored_key):
            return team

    raise ValueError("Unauthorized")


def get_current_employee_team(api_key: str = Security(api_key_header)) -> str:
    """FastAPI dependency for API-key authentication."""
    try:
        return resolve_employee_team(api_key)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized"
        )
