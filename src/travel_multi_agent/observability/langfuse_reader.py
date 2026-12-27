
import time
from typing import Any

from langfuse import Langfuse

from travel_multi_agent.config.settings import get_langfuse_read_settings


def get_langfuse_reader() -> Langfuse:
    settings = get_langfuse_read_settings()
    return Langfuse(
        public_key=settings.public_key,
        secret_key=settings.secret_key,
        base_url=settings.base_url,
        tracing_enabled=False,
    )


def get_trace_observations(
    client: Langfuse,
    trace_id: str,
    page_size: int = 100,
) -> list:
    observations = []
    cursor = None

    while True:
        response = client.api.observations.get_many(
            trace_id=trace_id,
            limit=page_size,
            cursor=cursor,
        )
        observations.extend(response.data)
        cursor = response.meta.cursor

        if not cursor:
            break

    return observations


def get_session_observations(
    client: Langfuse,
    session_id: str,
    page_size: int = 100,
) -> list:
    """Retrieve all observations belonging to a Langfuse session."""
    observations = []
    cursor = None

    while True:
        response = client.api.observations.get_many(
            session_id=session_id,
            limit=page_size,
            cursor=cursor,
        )
        observations.extend(response.data)
        cursor = response.meta.cursor

        if not cursor:
            break

    return observations


def get_trace_ids_by_session(
    client: Langfuse,
    session_id: str,
) -> list[str]:
    """Return all unique trace IDs associated with a session."""
    observations = get_session_observations(client, session_id)

    return sorted({
        observation.trace_id
        for observation in observations
        if observation.trace_id
    })


def get_agent_observations(
    observations: list,
    agent_names: set[str],
) -> list:
    return sorted(
        [
            observation
            for observation in observations
            if observation.name in agent_names
            and observation.type == "TOOL"
        ],
        key=lambda observation: observation.start_time,
    )



def wait_for_session_agent_observations(
    client: Langfuse,
    session_id: str,
    expected_agents: set[str],
    known_agents: set[str] | None = None,
    timeout: float = 60.0,
    poll_interval: float = 2.0,
    stable_polls: int = 3,
) -> list:
    """
    Poll Langfuse until expected agent TOOL observations appear
    and all known agent observations remain stable.

    Unexpected agent calls are included in the stability check.
    The returned observations are not automatically considered a PASS.
    """
    if timeout <= 0 or poll_interval <= 0 or stable_polls < 1:
        raise ValueError("Invalid polling configuration.")

    tracked_agents = known_agents or expected_agents

    deadline = time.monotonic() + timeout
    previous_signature = None
    consecutive_stable_polls = 0
    latest_observations = []

    while time.monotonic() < deadline:
        latest_observations = get_session_observations(
            client,
            session_id,
        )

        agent_observations = get_agent_observations(
            latest_observations,
            tracked_agents,
        )

        actual_names = {
            observation.name
            for observation in agent_observations
        }

        signature = tuple(sorted(
            (
                observation.trace_id,
                observation.id,
                observation.name,
            )
            for observation in agent_observations
        ))

        if expected_agents.issubset(actual_names):
            if signature == previous_signature:
                consecutive_stable_polls += 1
            else:
                consecutive_stable_polls = 1

            if consecutive_stable_polls >= stable_polls:
                return latest_observations
        else:
            consecutive_stable_polls = 0

        previous_signature = signature
        time.sleep(min(poll_interval, max(0, deadline - time.monotonic())))

    return latest_observations


def find_trace_id_by_session(
    client: Langfuse,
    session_id: str,
) -> str:
    """Backward-compatible helper for sessions containing exactly one trace."""
    trace_ids = get_trace_ids_by_session(client, session_id)

    if not trace_ids:
        raise LookupError("No matching Langfuse trace was found.")

    if len(trace_ids) > 1:
        raise ValueError("Multiple matching Langfuse traces were found.")

    return trace_ids[0]
