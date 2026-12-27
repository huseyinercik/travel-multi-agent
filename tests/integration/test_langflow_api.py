
import os
from uuid import uuid4

import pytest

from travel_multi_agent.evaluation.routing_evaluator import (
    evaluate_agent_routing,
)
from travel_multi_agent.observability.langfuse_reader import (
    get_agent_observations,
    get_langfuse_reader,
    get_trace_ids_by_session,
    wait_for_session_agent_observations,
)
from travel_multi_agent.orchestration.langflow_client import (
    LangflowClient,
    LangflowClientError,
    LangflowConnectionError,
    LangflowHTTPError,
    LangflowTimeoutError,
)

_INTEGRATION_ENABLED = (
    os.environ.get("RUN_LANGFLOW_INTEGRATION_TESTS", "").strip().lower()
    == "true"
)

pytestmark = pytest.mark.skipif(
    not _INTEGRATION_ENABLED,
    reason="Set RUN_LANGFLOW_INTEGRATION_TESTS=true to run live Langflow tests.",
)

KNOWN_AGENT_NAMES = {
    "travel_research",
    "restaurant_research",
    "itinerary_planning",
    "review_validation",
}

SCENARIOS = [
    pytest.param(
        "travel_only",
        (
            "Kapadokya'daki önemli turistik yerleri araştır. "
            "Her yer için kısa açıklama, konum ve ziyaret bilgilerini "
            "içeren Place Card kayıtları oluştur. Restoran araştırması "
            "yapma. Gezi programı oluşturma ve doğrulama yapma."
        ),
        {"travel_research"},
        id="travel-only",
    ),
    pytest.param(
        "restaurant_only",
        (
            "Kapadokya'daki yöresel yemekleri ve bu yemekleri "
            "deneyebileceğim restoranları araştır. Restaurant Card "
            "ve Dish Card kayıtları oluştur. Turistik yer araştırması "
            "yapma. Gezi programı oluşturma ve doğrulama yapma."
        ),
        {"restaurant_research"},
        id="restaurant-only",
    ),
    pytest.param(
        "planning_review",
        (
            "Kapadokya'daki önemli turistik noktaları araştır. "
            "Bu noktaları kullanarak 3 günlük bir gezi programı oluştur. "
            "Programı araştırma sonuçlarıyla karşılaştırarak doğrula. "
            "Restoran veya yöresel yemek araştırması yapma."
        ),
        {
            "travel_research",
            "itinerary_planning",
            "review_validation",
        },
        id="planning-and-review",
    ),
    pytest.param(
        "full_workflow",
        (
            "Kapadokya'da 3 günlük bir tatil planlıyorum. "
            "Önemli turistik noktaları araştır. Yöresel yemekleri "
            "ve bu yemekleri deneyebileceğim restoranları bul. "
            "Araştırma sonuçlarını kullanarak 3 günlük günlük gezi "
            "programı oluştur. Son olarak programı kaynak "
            "araştırmalarıyla karşılaştırarak doğrula."
        ),
        {
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        },
        id="full-workflow",
    ),
]


@pytest.mark.parametrize(
    "scenario_name,prompt,expected_agents",
    SCENARIOS,
)
def test_langflow_agent_routing(
    scenario_name: str,
    prompt: str,
    expected_agents: set[str],
):
    client = LangflowClient()
    session_id = f"{scenario_name}-{uuid4()}"

    try:
        response = client.run_workflow(
            prompt,
            session_id=session_id,
        )
    except LangflowTimeoutError:
        pytest.fail("Langflow integration request timed out.", pytrace=False)
    except LangflowConnectionError:
        pytest.fail("Could not connect to the Langflow server.", pytrace=False)
    except LangflowHTTPError:
        pytest.fail("Langflow returned an unsuccessful HTTP response.", pytrace=False)
    except LangflowClientError:
        pytest.fail("Langflow request or response processing failed.", pytrace=False)

    assert isinstance(response, dict), "Langflow response JSON was not an object."
    assert response.get("status") == "completed", "Workflow did not complete."
    assert response.get("has_errors") is False, "Workflow reported errors."

    output = response.get("output")
    assert isinstance(output, dict), "Workflow output object is missing."

    output_text = output.get("text")
    assert isinstance(output_text, str) and output_text.strip(), (
        "Workflow output text is missing or empty."
    )

    print(f"\nScenario: {scenario_name}")
    print(f"Session ID: {session_id}")
    print("Langflow execution: completed")

    langfuse_client = get_langfuse_reader()

    try:
        observations = wait_for_session_agent_observations(
            client=langfuse_client,
            session_id=session_id,
            expected_agents=expected_agents,
            timeout=120,
            poll_interval=3,
            stable_polls=3,
        )

        agent_observations = get_agent_observations(
            observations,
            KNOWN_AGENT_NAMES,
        )

        actual_agents = [
            observation.name
            for observation in agent_observations
        ]

        trace_ids = get_trace_ids_by_session(
            langfuse_client,
            session_id,
        )

        routing_result = evaluate_agent_routing(
            expected_agents=expected_agents,
            actual_agent_names=actual_agents,
        )

        print(f"Trace IDs: {trace_ids}")
        print(f"Expected agents: {sorted(expected_agents)}")
        print(f"Actual agents: {sorted(actual_agents)}")
        print(f"Missing agents: {sorted(routing_result.missing_agents)}")
        print(f"Unexpected agents: {sorted(routing_result.unexpected_agents)}")
        print(f"Duplicate agents: {sorted(routing_result.duplicate_agents)}")

        assert not routing_result.missing_agents
        assert not routing_result.unexpected_agents
        assert not routing_result.duplicate_agents

    finally:
        langfuse_client.shutdown()
