from __future__ import annotations

import requests
import pytest

from src.contracts import SourceInput
from src.providers.ollama_provider import OllamaProvider


def test_ollama_provider_restricts_to_localhost():
    with pytest.raises(ValueError):
        OllamaProvider("qwen3:4b-instruct", base_url="https://example.com")


def test_ollama_provider_maps_connection_error(monkeypatch, valid_input):
    def raise_connection_error(*args, **kwargs):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(requests, "post", raise_connection_error)
    provider = OllamaProvider("qwen3:4b-instruct")
    with pytest.raises(Exception) as error:
        provider.generate(SourceInput.model_validate(valid_input))
    assert getattr(error.value, "code", None) == "PROVIDER_UNAVAILABLE"


def test_ollama_provider_rejects_unexpected_json_shape(monkeypatch, valid_input):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return ["unexpected"]

    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: FakeResponse())
    provider = OllamaProvider("qwen3:4b-instruct")
    with pytest.raises(Exception) as error:
        provider.generate(SourceInput.model_validate(valid_input))
    assert getattr(error.value, "code", None) == "PROVIDER_INVALID_RESPONSE"
