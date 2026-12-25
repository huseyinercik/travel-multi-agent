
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
    """Fetch all observations belonging to a Langfuse trace."""

    observations = []

    response = client.api.observations.get_many(
        trace_id=trace_id,
        limit=page_size,
    )

    observations.extend(response.data)

    while response.meta.cursor:
        response = client.api.observations.get_many(
            trace_id=trace_id,
            limit=page_size,
            cursor=response.meta.cursor,
        )

        observations.extend(response.data)

    return observations


def get_agent_observations(
    observations: list,
    agent_names: set[str],
) -> list:
    """Return observations matching the configured agent names."""

    return sorted(
        [
            observation
            for observation in observations
            if observation.name in agent_names
        ],
        key=lambda observation: observation.start_time,
    )
