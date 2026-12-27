
import os
from uuid import uuid4

import pytest

from tests.data.agent_routing_scenarios import (
    EXTENDED_ROUTING_SCENARIOS,
)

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


@pytest.mark.parametrize(
    "scenario",
    EXTENDED_ROUTING_SCENARIOS,
    ids=[
        scenario["id"]
        for scenario in EXTENDED_ROUTING_SCENARIOS
    ],
)
def test_extended_agent_routing(scenario: dict):
    scenario_id = scenario["id"]
    prompt = scenario["kullanici_istegi"]
    expected_agents = set(scenario["beklenen_agentlar"])

    client = LangflowClient()
    session_id = f"{scenario_id}-{uuid4()}"

    try:
        response = client.run_workflow(
            prompt,
            session_id=session_id,
        )

    except LangflowTimeoutError:
        pytest.fail(
            f"{scenario_id}: Langflow isteği zaman aşımına uğradı.",
            pytrace=False,
        )

    except LangflowConnectionError:
        pytest.fail(
            f"{scenario_id}: Langflow sunucusuna bağlanılamadı.",
            pytrace=False,
        )

    except LangflowHTTPError:
        pytest.fail(
            f"{scenario_id}: Langflow başarısız HTTP yanıtı döndürdü.",
            pytrace=False,
        )

    except LangflowClientError:
        pytest.fail(
            f"{scenario_id}: Langflow istemci hatası oluştu.",
            pytrace=False,
        )

    assert isinstance(response, dict), (
        "Langflow yanıtı geçerli bir JSON nesnesi değil."
    )

    assert response.get("status") == "completed", (
        "Workflow başarıyla tamamlanmadı."
    )

    assert response.get("has_errors") is False, (
        "Workflow hata bildirdi."
    )

    output = response.get("output")

    assert isinstance(output, dict), (
        "Workflow çıktı nesnesi bulunamadı."
    )

    output_text = output.get("text")

    assert isinstance(output_text, str) and output_text.strip(), (
        "Workflow çıktısı boş veya eksik."
    )

    print(f"\nSenaryo: {scenario_id}")
    print(f"Açıklama: {scenario['aciklama']}")
    print(f"Session ID: {session_id}")
    print("Langflow çalıştırması: Tamamlandı")

    langfuse_client = get_langfuse_reader()

    try:
        observations = wait_for_session_agent_observations(
            client=langfuse_client,
            session_id=session_id,
            expected_agents=expected_agents,
            known_agents=KNOWN_AGENT_NAMES,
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

        print(f"Trace ID'leri: {trace_ids}")
        print(f"Beklenen agent'lar: {sorted(expected_agents)}")
        print(f"Gerçek agent çağrıları: {actual_agents}")
        print(
            f"Eksik agent'lar: "
            f"{sorted(routing_result.missing_agents)}"
        )
        print(
            f"Beklenmeyen agent'lar: "
            f"{sorted(routing_result.unexpected_agents)}"
        )
        print(
            f"Tekrarlanan agent'lar: "
            f"{sorted(routing_result.duplicate_agents)}"
        )

        assert not routing_result.missing_agents, (
            f"{scenario_id}: Gerekli agent çağrıları eksik."
        )

        assert not routing_result.unexpected_agents, (
            f"{scenario_id}: Beklenmeyen agent çağrıları bulundu."
        )

        assert not routing_result.duplicate_agents, (
            f"{scenario_id}: Tekrarlanan agent çağrıları bulundu."
        )

    finally:
        langfuse_client.shutdown()
