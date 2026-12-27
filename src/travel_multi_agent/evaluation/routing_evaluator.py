
from dataclasses import dataclass


@dataclass(frozen=True)
class RoutingEvaluation:
    expected_agents: frozenset[str]
    actual_agents: frozenset[str]
    missing_agents: frozenset[str]
    unexpected_agents: frozenset[str]
    duplicate_agents: frozenset[str]

    @property
    def routing_pass(self) -> bool:
        return not (
            self.missing_agents
            or self.unexpected_agents
            or self.duplicate_agents
        )


def evaluate_agent_routing(
    expected_agents: set[str],
    actual_agent_names: list[str],
) -> RoutingEvaluation:
    """Evaluate agent routing without checking execution order."""

    expected = frozenset(expected_agents)
    actual = frozenset(actual_agent_names)

    missing = expected - actual
    unexpected = actual - expected

    duplicate = frozenset(
        agent_name
        for agent_name in actual_agent_names
        if actual_agent_names.count(agent_name) > 1
    )

    return RoutingEvaluation(
        expected_agents=expected,
        actual_agents=actual,
        missing_agents=missing,
        unexpected_agents=unexpected,
        duplicate_agents=duplicate,
    )
