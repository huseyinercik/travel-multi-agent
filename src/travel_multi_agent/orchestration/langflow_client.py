import math
from typing import Any

import requests

from travel_multi_agent.config.settings import get_settings


class LangflowClientError(RuntimeError):
    """Base error for safe Langflow client failures."""


class LangflowHTTPError(LangflowClientError):
    """Raised when Langflow returns an unsuccessful HTTP status."""


class LangflowConnectionError(LangflowClientError):
    """Raised when the Langflow server cannot be reached."""


class LangflowTimeoutError(LangflowClientError):
    """Raised when the Langflow request times out."""


class LangflowClient:
    def __init__(self, timeout: float | None = None) -> None:
        self._settings = get_settings()
        configured_timeout = (
            self._settings.langflow_timeout if timeout is None else timeout
        )
        try:
            validated_timeout = float(configured_timeout)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(
                "timeout must be a positive finite number of seconds."
            ) from None
        if (
            isinstance(configured_timeout, bool)
            or not math.isfinite(validated_timeout)
            or validated_timeout <= 0
        ):
            raise ValueError("timeout must be a positive finite number of seconds.")
        self._timeout = validated_timeout

    def run_workflow(
        self,
        input_value: str,
        session_id: str,
    ) -> Any:
        url = f"{self._settings.langflow_base_url.rstrip('/')}/api/v2/workflows"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self._settings.langflow_api_key,
        }
        payload = {
            "flow_id": self._settings.langflow_flow_id,
            "input_value": input_value,
            "mode": "sync",
            "session_id": session_id,
        }

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=self._timeout,
            )
            response.raise_for_status()
        except requests.Timeout:
            raise LangflowTimeoutError("The Langflow request timed out.") from None
        except requests.ConnectionError:
            raise LangflowConnectionError(
                "Could not connect to the Langflow server."
            ) from None
        except requests.HTTPError as error:
            status_code = getattr(error.response, "status_code", None)
            if status_code is None:
                raise LangflowHTTPError(
                    "Langflow returned an unsuccessful HTTP response."
                ) from None
            raise LangflowHTTPError(
                f"Langflow returned HTTP status {status_code}."
            ) from None
        except requests.RequestException:
            raise LangflowClientError("The Langflow request failed.") from None

        try:
            return response.json()
        except ValueError:
            raise LangflowClientError(
                "Langflow returned a response that is not valid JSON."
            ) from None
