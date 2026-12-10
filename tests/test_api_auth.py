import importlib

import pytest


@pytest.fixture()
def auth_module(monkeypatch):
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setenv("HR_API_KEY", "hr-secret-key")
    monkeypatch.setenv("FINANCE_API_KEY", "finance-secret-key")
    monkeypatch.setenv("GENERAL_API_KEY", "_general-leading-underscore")
    monkeypatch.delenv("ENGINEERING_API_KEY", raising=False)

    import src.config as config

    importlib.reload(config)

    import src.api.auth as auth

    importlib.reload(auth)
    return auth


def test_general_key_without_leading_underscore(auth_module):
    team = auth_module.resolve_employee_team("general-leading-underscore")
    assert team == "general"


def test_general_key_with_leading_underscore(auth_module):
    team = auth_module.resolve_employee_team("_general-leading-underscore")
    assert team == "general"


def test_full_general_key_uses_compare_digest(auth_module):
    from src.config import GENERAL_API_KEY

    assert GENERAL_API_KEY == "_general-leading-underscore"
    team = auth_module.resolve_employee_team(GENERAL_API_KEY)
    assert team == "general"
    assert "general-leading-underscore" in auth_module.API_KEYS