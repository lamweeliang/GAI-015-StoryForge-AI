from __future__ import annotations

from urllib.parse import urlparse

import requests

from ..contracts import SourceInput
from ..prompt_loader import build_ollama_messages
from .base import ProviderError


ALLOWED_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class OllamaProvider:
    """Small, local-only adapter for the Ollama HTTP API."""

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        prompt_version: str = "1.2",
        timeout_seconds: float = 60.0,
        max_response_chars: int = 100_000,
    ):
        self.model = model.strip()
        self.base_url = self._validate_base_url(base_url)
        self.prompt_version = prompt_version
        self.timeout_seconds = timeout_seconds
        self.max_response_chars = max_response_chars
        if not self.model:
            raise ValueError("An Ollama model name is required")

    @staticmethod
    def _validate_base_url(base_url: str) -> str:
        parsed = urlparse(base_url.strip())
        if parsed.scheme not in {"http", "https"} or parsed.hostname not in ALLOWED_LOCAL_HOSTS:
            raise ValueError("Ollama base URL must point to localhost")
        if parsed.username or parsed.password:
            raise ValueError("Ollama base URL must not contain credentials")
        return base_url.rstrip("/")

    def health_check(self) -> tuple[bool, str]:
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=min(5.0, self.timeout_seconds),
            )
            response.raise_for_status()
            return True, "Ollama is reachable"
        except requests.ConnectionError:
            return False, "Ollama is not reachable at the configured local URL"
        except requests.Timeout:
            return False, "Ollama health check timed out"
        except requests.RequestException as exc:
            return False, f"Ollama health check failed: {exc.__class__.__name__}"

    def generate(self, source: SourceInput) -> str:
        payload = {
            "model": self.model,
            "messages": build_ollama_messages(source, self.prompt_version),
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "num_predict": 2_000,
            },
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
        except requests.ConnectionError as exc:
            raise ProviderError(
                "PROVIDER_UNAVAILABLE",
                "Ollama is unavailable. Start Ollama or use deterministic Mock mode.",
                retryable=True,
            ) from exc
        except requests.Timeout as exc:
            raise ProviderError(
                "PROVIDER_TIMEOUT",
                "The Ollama request exceeded the configured timeout.",
                retryable=True,
            ) from exc
        except requests.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else "unknown"
            raise ProviderError(
                "PROVIDER_HTTP_ERROR",
                f"Ollama returned HTTP status {status_code}. Check the model name and Ollama status.",
                retryable=False,
            ) from exc
        except requests.RequestException as exc:
            raise ProviderError(
                "PROVIDER_ERROR",
                f"Ollama request failed: {exc.__class__.__name__}.",
                retryable=True,
            ) from exc

        try:
            payload_json = response.json()
        except ValueError as exc:
            raise ProviderError(
                "PROVIDER_INVALID_JSON",
                "Ollama returned a response that was not valid JSON.",
                retryable=False,
            ) from exc

        if not isinstance(payload_json, dict):
            raise ProviderError(
                "PROVIDER_INVALID_RESPONSE",
                "Ollama returned JSON in an unexpected shape.",
                retryable=False,
            )
        message_payload = payload_json.get("message")
        content = (
            message_payload.get("content")
            if isinstance(message_payload, dict)
            else None
        )
        if not isinstance(content, str):
            content = payload_json.get("response")
        if not isinstance(content, str) or not content.strip():
            raise ProviderError(
                "PROVIDER_INVALID_RESPONSE",
                "Ollama returned no textual model content.",
                retryable=False,
            )
        if len(content) > self.max_response_chars:
            raise ProviderError(
                "PROVIDER_RESPONSE_TOO_LARGE",
                "Ollama returned more text than the configured output limit.",
                retryable=False,
            )
        return content.strip()
