import math
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(dotenv_path=_PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    langflow_api_key: str = field(repr=False)
    langflow_base_url: str
    langflow_flow_id: str
    langflow_timeout: float = 30.0


def _load_environment() -> dict[str, str]:
    return {
        "LANGFLOW_API_KEY": os.getenv("LANGFLOW_API_KEY", ""),
        "LANGFLOW_BASE_URL": os.getenv("LANGFLOW_BASE_URL", ""),
        "LANGFLOW_FLOW_ID": os.getenv("LANGFLOW_FLOW_ID", ""),
    }


def _validate_required_values(values: dict[str, str]) -> None:
    missing = [name for name, value in values.items() if not value.strip()]
    if missing:
        names = ", ".join(missing)
        raise ValueError(
            f"Missing required environment variable(s): {names}. "
            "Set them in the project-root .env file or environment."
        )


def _load_timeout() -> float:
    raw_timeout = os.getenv("LANGFLOW_TIMEOUT")
    try:
        timeout = 30.0 if raw_timeout is None else float(raw_timeout)
    except ValueError:
        raise ValueError(
            "LANGFLOW_TIMEOUT must be a positive finite number of seconds."
        ) from None
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError(
            "LANGFLOW_TIMEOUT must be a positive finite number of seconds."
        )
    return timeout


def get_settings() -> Settings:
    values = _load_environment()
    _validate_required_values(values)
    timeout = _load_timeout()
    return Settings(
        langflow_api_key=values["LANGFLOW_API_KEY"].strip(),
        langflow_base_url=values["LANGFLOW_BASE_URL"].strip(),
        langflow_flow_id=values["LANGFLOW_FLOW_ID"].strip(),
        langflow_timeout=timeout,
    )

@dataclass(frozen=True)
class LangfuseReadSettings:
    public_key: str = field(repr=False)
    secret_key: str = field(repr=False)
    base_url: str


def get_langfuse_read_settings() -> LangfuseReadSettings:
    public_key = os.getenv("LANGFUSE_READ_PUBLIC_KEY", "").strip()
    secret_key = os.getenv("LANGFUSE_READ_SECRET_KEY", "").strip()
    base_url = os.getenv("LANGFUSE_BASE_URL", "").strip()

    values = {
        "LANGFUSE_READ_PUBLIC_KEY": public_key,
        "LANGFUSE_READ_SECRET_KEY": secret_key,
        "LANGFUSE_BASE_URL": base_url,
    }

    _validate_required_values(values)

    return LangfuseReadSettings(
        public_key=public_key,
        secret_key=secret_key,
        base_url=base_url,
    )