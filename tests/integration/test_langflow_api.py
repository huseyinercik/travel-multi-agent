import os

import pytest

from travel_multi_agent.orchestration.langflow_client import (
    LangflowClient,
    LangflowClientError,
    LangflowConnectionError,
    LangflowHTTPError,
    LangflowTimeoutError,
)

_INTEGRATION_ENABLED = (
    os.environ.get("RUN_LANGFLOW_INTEGRATION_TESTS", "").strip().lower() == "true"
)
pytestmark = pytest.mark.skipif(
    not _INTEGRATION_ENABLED,
    reason="Set RUN_LANGFLOW_INTEGRATION_TESTS=true to run the live Langflow test.",
)


def test_langflow_workflow_completes_successfully():
    client = LangflowClient()
    try:
        response = client.run_workflow("Kapadokya'da gezilecek yerler nereler?")
    except LangflowTimeoutError:
        pytest.fail("Langflow integration request timed out.", pytrace=False)
    except LangflowConnectionError:
        pytest.fail("Could not connect to the Langflow server.", pytrace=False)
    except LangflowHTTPError:
        pytest.fail("Langflow returned an unsuccessful HTTP response.", pytrace=False)
    except LangflowClientError:
        pytest.fail("Langflow request or response processing failed.", pytrace=False)

    if not isinstance(response, dict):
        pytest.fail("Langflow response JSON was not an object.", pytrace=False)
    if response.get("status") != "completed":
        pytest.fail("Langflow response status was not completed.", pytrace=False)
    if response.get("has_errors") is not False:
        pytest.fail("Langflow response reported errors.", pytrace=False)

    output = response.get("output")
    if not isinstance(output, dict):
        pytest.fail("Langflow response did not contain an output object.", pytrace=False)

    output_text = output.get("text")
    if not isinstance(output_text, str) or not output_text.strip():
        pytest.fail("Langflow response output text was missing or empty.", pytrace=False)

    print(
        "Langflow integration passed: HTTP request succeeded; "
        "status=completed; has_errors=false; output_text=present."
    )
