from __future__ import annotations

import json

from src.contracts import SourceInput
from src.pipeline import generate_user_stories
from src.providers.base import ProviderError
from src.providers.mock_provider import MockProvider


class StaticProvider:
    def __init__(self, raw_response: str):
        self.raw_response = raw_response
        self.calls = 0

    def generate(self, source: SourceInput) -> str:
        self.calls += 1
        return self.raw_response


class ErrorProvider:
    def __init__(self, code: str):
        self.code = code
        self.calls = 0

    def generate(self, source: SourceInput) -> str:
        self.calls += 1
        raise ProviderError(
            self.code,
            "simulated provider failure",
            retryable=self.code in {"PROVIDER_UNAVAILABLE", "PROVIDER_TIMEOUT"},
        )


def valid_mock_json(valid_input: dict) -> dict:
    source = SourceInput.model_validate(valid_input)
    return json.loads(MockProvider().generate(source))


def test_empty_input_is_rejected_before_provider_call():
    provider = StaticProvider("{}")
    response = generate_user_stories({}, provider_mode="mock", provider=provider)
    assert response.status.value == "rejected"
    assert response.errors[0].code == "INVALID_INPUT"
    assert provider.calls == 0


def test_excessively_long_input_is_rejected():
    raw = {
        "project_name": "Long Brief",
        "domain": "fictional system",
        "business_brief": "x" * 10_001,
        "target_users": ["customer"],
        "desired_outcomes": ["complete a stated goal"],
    }
    response = generate_user_stories(raw, provider_mode="mock")
    assert response.status.value == "rejected"
    assert response.errors[0].code == "INVALID_INPUT"


def test_invalid_json_model_response():
    provider = StaticProvider("{not json")
    response = generate_user_stories(
        {
            "project_name": "Valid Project",
            "domain": "fictional service",
            "business_brief": "A customer can submit a request and view its status in the fictional service.",
            "target_users": ["customer"],
            "desired_outcomes": ["understand request status"],
        },
        provider_mode="mock",
        provider=provider,
    )
    assert response.status.value == "error"
    assert response.errors[0].code == "PROVIDER_INVALID_JSON"


def test_missing_output_fields_are_rejected_as_schema_error(valid_input):
    provider = StaticProvider("{}")
    response = generate_user_stories(valid_input, provider_mode="mock", provider=provider)
    assert response.status.value == "error"
    assert response.errors[0].code == "OUTPUT_SCHEMA_INVALID"


def test_invalid_source_reference_is_rejected(valid_input):
    output = valid_mock_json(valid_input)
    output["stories"][0]["source_refs"] = ["target_users[99]"]
    provider = StaticProvider(json.dumps(output))
    response = generate_user_stories(valid_input, provider_mode="mock", provider=provider)
    assert response.status.value == "rejected"
    assert response.errors[0].code == "INVALID_SOURCE_REFERENCE"


def test_unsupported_business_rule_is_rejected(valid_input):
    output = valid_mock_json(valid_input)
    output["stories"][0]["title"] = "Use a payment provider"
    provider = StaticProvider(json.dumps(output))
    response = generate_user_stories(valid_input, provider_mode="mock", provider=provider)
    assert response.status.value == "rejected"
    assert response.errors[0].code == "UNSUPPORTED_CONTENT"


def test_duplicate_story_ids_are_rejected_as_schema_error(valid_input):
    output = valid_mock_json(valid_input)
    output["stories"][1]["id"] = output["stories"][0]["id"]
    provider = StaticProvider(json.dumps(output))
    response = generate_user_stories(valid_input, provider_mode="mock", provider=provider)
    assert response.status.value == "error"
    assert response.errors[0].code == "OUTPUT_SCHEMA_INVALID"


def test_ollama_unavailable_is_explicit(valid_input):
    provider = ErrorProvider("PROVIDER_UNAVAILABLE")
    response = generate_user_stories(
        valid_input,
        provider_mode="ollama",
        model="qwen3:4b-instruct",
        provider=provider,
    )
    assert response.status.value == "error"
    assert response.generation.mode == "ollama"
    assert response.generation.is_mock is False
    assert response.errors[0].code == "PROVIDER_UNAVAILABLE"


def test_model_timeout_is_explicit(valid_input):
    provider = ErrorProvider("PROVIDER_TIMEOUT")
    response = generate_user_stories(
        valid_input,
        provider_mode="ollama",
        model="qwen3:4b-instruct",
        provider=provider,
    )
    assert response.status.value == "error"
    assert response.errors[0].code == "PROVIDER_TIMEOUT"


def test_explicit_mock_fallback_is_labelled(valid_input):
    provider = ErrorProvider("PROVIDER_UNAVAILABLE")
    response = generate_user_stories(
        valid_input,
        provider_mode="ollama",
        model="qwen3:4b-instruct",
        allow_mock_fallback=True,
        provider=provider,
    )
    assert response.status.value == "success"
    assert response.generation.mode == "mock"
    assert response.generation.is_mock is True
    assert any(warning.code == "MOCK_FALLBACK" for warning in response.warnings)


def test_output_size_limit_is_explicit(valid_input):
    provider = StaticProvider("x" * 100_001)
    response = generate_user_stories(valid_input, provider_mode="mock", provider=provider)
    assert response.status.value == "error"
    assert response.errors[0].code == "PROVIDER_RESPONSE_TOO_LARGE"
