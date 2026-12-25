
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock

from travel_multi_agent.observability.langfuse_reader import (
    get_agent_observations,
    get_trace_observations,
)


def make_observation(name: str, second: int):
    return SimpleNamespace(
        name=name,
        start_time=datetime(
            2026, 12, 23, 20, 0, second,
            tzinfo=timezone.utc,
        ),
    )


def test_get_trace_observations_single_page():
    observations = [
        make_observation("travel_research", 1),
        make_observation("restaurant_research", 2),
    ]

    client = Mock()
    client.api.observations.get_many.return_value = SimpleNamespace(
        data=observations,
        meta=SimpleNamespace(cursor=None),
    )

    result = get_trace_observations(client, "test-trace-id")

    assert result == observations
    client.api.observations.get_many.assert_called_once()


def test_get_trace_observations_multiple_pages():
    first_page = [
        make_observation("travel_research", 1),
    ]
    second_page = [
        make_observation("restaurant_research", 2),
    ]

    client = Mock()
    client.api.observations.get_many.side_effect = [
        SimpleNamespace(
            data=first_page,
            meta=SimpleNamespace(cursor="next-page"),
        ),
        SimpleNamespace(
            data=second_page,
            meta=SimpleNamespace(cursor=None),
        ),
    ]

    result = get_trace_observations(client, "test-trace-id")

    assert result == first_page + second_page
    assert client.api.observations.get_many.call_count == 2


def test_get_agent_observations_filters_and_sorts():
    observations = [
        make_observation("review_validation", 30),
        make_observation("travel_research", 10),
        make_observation("unrelated_observation", 5),
        make_observation("restaurant_research", 20),
    ]

    agent_names = {
        "travel_research",
        "restaurant_research",
        "review_validation",
    }

    result = get_agent_observations(observations, agent_names)

    assert [obs.name for obs in result] == [
        "travel_research",
        "restaurant_research",
        "review_validation",
    ]
