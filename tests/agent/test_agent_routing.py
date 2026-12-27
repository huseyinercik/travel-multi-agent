
import pytest

from travel_multi_agent.evaluation.routing_evaluator import (
    evaluate_agent_routing,
)
from tests.agent.cases.routing_cases import ROUTING_TEST_CASES


@pytest.mark.parametrize(
    "test_case",
    ROUTING_TEST_CASES,
    ids=lambda case: case.test_id,
)
def test_routing_evaluator_with_scenarios(test_case):
    # Simulated observations: actual Langfuse integration comes later.
    actual_agents = list(test_case.expected_agents)

    result = evaluate_agent_routing(
        expected_agents=set(test_case.expected_agents),
        actual_agent_names=actual_agents,
    )

    assert result.routing_pass is True
    assert result.missing_agents == frozenset()
    assert result.unexpected_agents == frozenset()
    assert result.duplicate_agents == frozenset()
