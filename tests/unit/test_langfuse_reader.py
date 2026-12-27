
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from travel_multi_agent.observability.langfuse_reader import (
    find_trace_id_by_session,
    get_agent_observations,
    get_session_observations,
    get_trace_ids_by_session,
    get_trace_observations,
    wait_for_session_agent_observations,
)

TEST_SESSION_ID = "test-session-001"


def make_observation(
    name: str,
    second: int,
    trace_id: str = "test-trace-id",
    observation_type: str = "TOOL",
):
    return SimpleNamespace(
        id=f"observation-{name}-{second}",
        name=name,
        type=observation_type,
        trace_id=trace_id,
        start_time=datetime(
            2026, 12, 23, 20, 0, second,
            tzinfo=timezone.utc,
        ),
    )


def make_response(data, cursor=None):
    return SimpleNamespace(
        data=data,
        meta=SimpleNamespace(cursor=cursor),
    )


def test_get_trace_observations_single_page():
    observations = [
        make_observation("travel_research", 1),
        make_observation("restaurant_research", 2),
    ]

    client = Mock()
    client.api.observations.get_many.return_value = make_response(
        observations
    )

    result = get_trace_observations(client, "test-trace-id")

    assert result == observations
    client.api.observations.get_many.assert_called_once()


def test_get_trace_observations_multiple_pages():
    first_page = [make_observation("travel_research", 1)]
    second_page = [make_observation("restaurant_research", 2)]

    client = Mock()
    client.api.observations.get_many.side_effect = [
        make_response(first_page, "next-page"),
        make_response(second_page),
    ]

    result = get_trace_observations(client, "test-trace-id")

    assert result == first_page + second_page
    assert client.api.observations.get_many.call_count == 2


def test_get_session_observations_single_page():
    observations = [
        make_observation("travel_research", 1),
        make_observation("review_validation", 2),
    ]

    client = Mock()
    client.api.observations.get_many.return_value = make_response(
        observations
    )

    result = get_session_observations(client, TEST_SESSION_ID)

    assert result == observations
    client.api.observations.get_many.assert_called_once_with(
        session_id=TEST_SESSION_ID,
        limit=100,
        cursor=None,
    )


def test_get_session_observations_multiple_pages():
    first_page = [
        make_observation("travel_research", 1, "trace-001")
    ]
    second_page = [
        make_observation("review_validation", 2, "trace-002")
    ]

    client = Mock()
    client.api.observations.get_many.side_effect = [
        make_response(first_page, "next-page"),
        make_response(second_page),
    ]

    result = get_session_observations(client, TEST_SESSION_ID)

    assert result == first_page + second_page
    assert client.api.observations.get_many.call_count == 2

    second_call = client.api.observations.get_many.call_args_list[1]
    assert second_call.kwargs["cursor"] == "next-page"


def test_get_trace_ids_by_session_returns_unique_trace_ids():
    observations = [
        make_observation("travel_research", 1, "trace-001"),
        make_observation("review_validation", 2, "trace-002"),
        make_observation("restaurant_research", 3, "trace-001"),
    ]

    client = Mock()
    client.api.observations.get_many.return_value = make_response(
        observations
    )

    result = get_trace_ids_by_session(client, TEST_SESSION_ID)

    assert result == ["trace-001", "trace-002"]


def test_get_agent_observations_filters_and_sorts():
    observations = [
        make_observation("review_validation", 30),
        make_observation("travel_research", 10),
        make_observation("unrelated_observation", 5),
        make_observation("restaurant_research", 20),
        make_observation(
            "itinerary_planning",
            15,
            observation_type="SPAN",
        ),
    ]

    agent_names = {
        "travel_research",
        "restaurant_research",
        "itinerary_planning",
        "review_validation",
    }

    result = get_agent_observations(observations, agent_names)

    assert [obs.name for obs in result] == [
        "travel_research",
        "restaurant_research",
        "review_validation",
    ]


def test_find_trace_id_by_session_returns_unique_trace():
    client = Mock()
    client.api.observations.get_many.return_value = make_response(
        [
            make_observation(
                "travel_research",
                10,
                trace_id="expected-trace-id",
            ),
        ]
    )

    result = find_trace_id_by_session(client, TEST_SESSION_ID)

    assert result == "expected-trace-id"


def test_find_trace_id_by_session_raises_when_no_trace_found():
    client = Mock()
    client.api.observations.get_many.return_value = make_response([])

    with pytest.raises(LookupError, match="No matching Langfuse trace"):
        find_trace_id_by_session(client, TEST_SESSION_ID)


def test_find_trace_id_by_session_raises_when_multiple_traces_found():
    client = Mock()
    client.api.observations.get_many.return_value = make_response(
        [
            make_observation("travel_research", 10, "trace-001"),
            make_observation("review_validation", 20, "trace-002"),
        ]
    )

    with pytest.raises(ValueError, match="Multiple matching Langfuse traces"):
        find_trace_id_by_session(client, TEST_SESSION_ID)


def test_wait_for_session_agent_observations_returns_when_complete():
    observations = [
        make_observation("travel_research", 10, "trace-001"),
        make_observation("restaurant_research", 20, "trace-001"),
        make_observation("itinerary_planning", 30, "trace-002"),
        make_observation("review_validation", 40, "trace-002"),
    ]

    client = Mock()
    client.api.observations.get_many.return_value = make_response(
        observations
    )

    expected_agents = {
        "travel_research",
        "restaurant_research",
        "itinerary_planning",
        "review_validation",
    }

    result = wait_for_session_agent_observations(
        client,
        TEST_SESSION_ID,
        expected_agents,
        timeout=5,
        poll_interval=0.1,
        stable_polls=1,
    )

    assert result == observations
