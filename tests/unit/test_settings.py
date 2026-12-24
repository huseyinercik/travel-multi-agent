import pytest

from travel_multi_agent.config import get_settings

from dataclasses import FrozenInstanceError


def test_settings_are_immutable(monkeypatch):
    monkeypatch.setenv("LANGFLOW_API_KEY", "test-api-key")
    monkeypatch.setenv("LANGFLOW_BASE_URL", "http://localhost:7860")
    monkeypatch.setenv("LANGFLOW_FLOW_ID", "test-flow-id")

    settings = get_settings()

    with pytest.raises(FrozenInstanceError):
        settings.langflow_timeout = 60.0


def test_get_settings_reads_required_environment_variables(monkeypatch):
    monkeypatch.setenv("LANGFLOW_API_KEY", "test-api-key")
    monkeypatch.setenv("LANGFLOW_BASE_URL", "http://localhost:7860")
    monkeypatch.setenv("LANGFLOW_FLOW_ID", "test-flow-id")
    monkeypatch.setenv("LANGFLOW_TIMEOUT", "45")

    settings = get_settings()

    assert settings.langflow_api_key == "test-api-key"
    assert settings.langflow_base_url == "http://localhost:7860"
    assert settings.langflow_flow_id == "test-flow-id"
    assert settings.langflow_timeout == 45.0
    assert "test-api-key" not in repr(settings)


def test_get_settings_defaults_timeout_to_30_seconds(monkeypatch):
    monkeypatch.setenv("LANGFLOW_API_KEY", "test-api-key")
    monkeypatch.setenv("LANGFLOW_BASE_URL", "http://localhost:7860")
    monkeypatch.setenv("LANGFLOW_FLOW_ID", "test-flow-id")
    monkeypatch.delenv("LANGFLOW_TIMEOUT", raising=False)

    assert get_settings().langflow_timeout == 30.0


@pytest.mark.parametrize("timeout", ["", "not-a-number", "0", "-1", "nan", "inf"])
def test_get_settings_rejects_invalid_timeout(monkeypatch, timeout):
    monkeypatch.setenv("LANGFLOW_API_KEY", "test-api-key")
    monkeypatch.setenv("LANGFLOW_BASE_URL", "http://localhost:7860")
    monkeypatch.setenv("LANGFLOW_FLOW_ID", "test-flow-id")
    monkeypatch.setenv("LANGFLOW_TIMEOUT", timeout)

    with pytest.raises(ValueError, match="LANGFLOW_TIMEOUT"):
        get_settings()

def test_get_settings_rejects_whitespace_only_required_values(monkeypatch):
    monkeypatch.setenv("LANGFLOW_API_KEY", "   ")
    monkeypatch.setenv("LANGFLOW_BASE_URL", "http://localhost:7860")
    monkeypatch.setenv("LANGFLOW_FLOW_ID", "test-flow-id")

    with pytest.raises(ValueError, match="LANGFLOW_API_KEY"):
        get_settings()

def test_get_settings_reports_missing_variables_without_values(monkeypatch):
    variable_names = (
        "LANGFLOW_API_KEY",
        "LANGFLOW_BASE_URL",
        "LANGFLOW_FLOW_ID",
    )
    for name in variable_names:
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(ValueError) as error:
        get_settings()

    message = str(error.value)
    for name in variable_names:
        assert name in message
