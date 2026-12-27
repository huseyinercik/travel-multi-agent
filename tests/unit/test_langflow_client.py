
from unittest.mock import Mock

import pytest
import requests

from travel_multi_agent.config import Settings
from travel_multi_agent.orchestration import langflow_client

_TEST_API_KEY = "fake-api-key-for-unit-tests"


@pytest.fixture
def client(monkeypatch):
    settings = Settings(
        langflow_api_key=_TEST_API_KEY,
        langflow_base_url="http://localhost:7860/",
        langflow_flow_id="test-flow-id",
    )
    monkeypatch.setattr(langflow_client, "get_settings", lambda: settings)
    return langflow_client.LangflowClient(timeout=2.5)


def test_run_workflow_posts_expected_payload_and_returns_json(
    client, monkeypatch
):
    response = Mock()
    response.json.return_value = {"result": "ok"}
    post = Mock(return_value=response)
    monkeypatch.setattr(langflow_client.requests, "post", post)

    result = client.run_workflow(
        "Plan a trip",
        session_id="test-session-001",
    )

    assert result == {"result": "ok"}
    post.assert_called_once_with(
        "http://localhost:7860/api/v2/workflows",
        headers={
            "Content-Type": "application/json",
            "x-api-key": _TEST_API_KEY,
        },
        json={
            "flow_id": "test-flow-id",
            "input_value": "Plan a trip",
            "mode": "sync",
            "session_id": "test-session-001",
        },
        timeout=2.5,
    )
    response.raise_for_status.assert_called_once_with()


def test_client_uses_configured_timeout_when_not_overridden(monkeypatch):
    settings = Settings(
        langflow_api_key=_TEST_API_KEY,
        langflow_base_url="http://localhost:7860",
        langflow_flow_id="test-flow-id",
        langflow_timeout=120.0,
    )
    monkeypatch.setattr(langflow_client, "get_settings", lambda: settings)

    response = Mock()
    response.json.return_value = {"result": "ok"}
    post = Mock(return_value=response)
    monkeypatch.setattr(langflow_client.requests, "post", post)

    client = langflow_client.LangflowClient()
    client.run_workflow(
        "Plan a trip",
        session_id="test-session-002",
    )

    assert post.call_args.kwargs["timeout"] == 120.0
    assert post.call_args.kwargs["json"]["session_id"] == "test-session-002"


def test_client_rejects_non_positive_timeout(monkeypatch):
    settings = Settings(
        langflow_api_key=_TEST_API_KEY,
        langflow_base_url="http://localhost:7860",
        langflow_flow_id="test-flow-id",
    )
    monkeypatch.setattr(langflow_client, "get_settings", lambda: settings)

    with pytest.raises(ValueError, match="positive finite number"):
        langflow_client.LangflowClient(timeout=0)


def test_http_error_does_not_expose_api_key_in_error_or_logs(
    client, monkeypatch, caplog
):
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError(
        f"HTTP failure: {_TEST_API_KEY}",
        response=Mock(status_code=401),
    )
    monkeypatch.setattr(
        langflow_client.requests,
        "post",
        Mock(return_value=response),
    )

    with pytest.raises(langflow_client.LangflowHTTPError) as error:
        client.run_workflow(
            "Plan a trip",
            session_id="test-session-003",
        )

    assert "401" in str(error.value)
    assert _TEST_API_KEY not in str(error.value)
    assert _TEST_API_KEY not in caplog.text


def test_connection_error_does_not_expose_api_key_in_error_or_logs(
    client, monkeypatch, caplog
):
    post = Mock(
        side_effect=requests.ConnectionError(f"Failure: {_TEST_API_KEY}")
    )
    monkeypatch.setattr(langflow_client.requests, "post", post)

    with pytest.raises(langflow_client.LangflowConnectionError) as error:
        client.run_workflow(
            "Plan a trip",
            session_id="test-session-004",
        )

    assert _TEST_API_KEY not in str(error.value)
    assert _TEST_API_KEY not in caplog.text


def test_timeout_does_not_expose_api_key_in_error_or_logs(
    client, monkeypatch, caplog
):
    post = Mock(
        side_effect=requests.Timeout(f"Failure: {_TEST_API_KEY}")
    )
    monkeypatch.setattr(langflow_client.requests, "post", post)

    with pytest.raises(langflow_client.LangflowTimeoutError) as error:
        client.run_workflow(
            "Plan a trip",
            session_id="test-session-005",
        )

    assert _TEST_API_KEY not in str(error.value)
    assert _TEST_API_KEY not in caplog.text
