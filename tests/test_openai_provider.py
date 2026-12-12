from __future__ import annotations

import json

import httpx
import pytest
from openai import APIStatusError, APITimeoutError, AuthenticationError, RateLimitError

from src.contracts import GenerationResponse, SourceInput
from src.pipeline import generate_user_stories
from src.providers.base import ProviderError
from src.providers.mock_provider import MockProvider
from src.providers.openai_provider import OpenAIProvider


class Usage:
    input_tokens = 220
    output_tokens = 180
    total_tokens = 400


class FakeOpenAIResponse:
    status = "completed"
    output = []
    usage = Usage()

    def __init__(self, parsed: GenerationResponse | None):
        self.output_parsed = parsed


class FakeResponses:
    def __init__(self, response: FakeOpenAIResponse | None = None, error: Exception | None = None):
        self.response = response
        self.error = error
        self.calls: list[dict] = []

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.response


class FakeClient:
    def __init__(self, response: FakeOpenAIResponse | None = None, error: Exception | None = None):
        self.responses = FakeResponses(response=response, error=error)


def _http_error_response(status: int) -> httpx.Response:
    return httpx.Response(
        status,
        request=httpx.Request("POST", "https://api.openai.com/v1/responses"),
    )


def _sample_source(valid_input: dict) -> SourceInput:
    return SourceInput.model_validate(valid_input)


def _sample_parsed_response(valid_input: dict) -> GenerationResponse:
    source = _sample_source(valid_input)
    return GenerationResponse.model_validate(
        json.loads(MockProvider(prompt_version="1.1").generate(source))
    )


def test_openai_structured_output_records_usage_and_cost(valid_input):
    fake_response = FakeOpenAIResponse(_sample_parsed_response(valid_input))
    fake_client = FakeClient(response=fake_response)
    provider = OpenAIProvider(
        model="gpt-5-mini",
        api_key="test-key-never-sent-to-model",
        client=fake_client,
    )
    result = provider.generate(_sample_source(valid_input))
    assert result.parsed_response is not None
    assert result.parsed_response.generation.provider == "openai"
    assert result.parsed_response.generation.model == "gpt-5-mini"
    assert result.usage.total_tokens == 400
    assert result.estimated_cost_usd == pytest.approx(0.000415)
    assert fake_client.responses.calls[0]["text_format"] is GenerationResponse
    input_text = json.dumps(fake_client.responses.calls[0]["input"])
    assert "test-key-never-sent-to-model" not in input_text


def test_openai_key_is_required(monkeypatch, valid_input):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    provider = OpenAIProvider(model="gpt-5-mini", api_key=None)
    with pytest.raises(ProviderError) as error:
        provider.generate(_sample_source(valid_input))
    assert error.value.code == "OPENAI_API_KEY_MISSING"


@pytest.mark.parametrize(
    ("exception", "expected_code"),
    [
        (
            AuthenticationError(
                "invalid key",
                response=_http_error_response(401),
                body={},
            ),
            "OPENAI_AUTHENTICATION_ERROR",
        ),
        (
            RateLimitError(
                "rate limited",
                response=_http_error_response(429),
                body={},
            ),
            "OPENAI_RATE_LIMITED",
        ),
        (
            APITimeoutError(request=httpx.Request("POST", "https://api.openai.com")),
            "OPENAI_TIMEOUT",
        ),
        (
            APIStatusError(
                "insufficient credits",
                response=_http_error_response(402),
                body={},
            ),
            "OPENAI_INSUFFICIENT_CREDITS",
        ),
    ],
)
def test_openai_failure_mapping(exception, expected_code, valid_input):
    fake_client = FakeClient(error=exception)
    provider = OpenAIProvider(
        model="gpt-5-mini",
        api_key="test-key",
        client=fake_client,
    )
    with pytest.raises(ProviderError) as error:
        provider.generate(_sample_source(valid_input))
    assert error.value.code == expected_code


def test_openai_invalid_or_incomplete_structured_output(valid_input):
    fake_client = FakeClient(response=FakeOpenAIResponse(parsed=None))
    provider = OpenAIProvider(
        model="gpt-5-mini",
        api_key="test-key",
        client=fake_client,
    )
    with pytest.raises(ProviderError) as error:
        provider.generate(_sample_source(valid_input))
    assert error.value.code == "OPENAI_INVALID_STRUCTURED_OUTPUT"


def test_openai_timeout_can_use_explicit_mock_fallback(valid_input):
    class FailingProvider:
        def generate(self, source):
            raise ProviderError("OPENAI_TIMEOUT", "simulated timeout", retryable=True)

    response = generate_user_stories(
        valid_input,
        provider_mode="openai",
        model="gpt-5-mini",
        allow_mock_fallback=True,
        provider=FailingProvider(),
    )
    assert response.status.value == "success"
    assert response.generation.is_mock is True
    assert any(warning.code == "MOCK_FALLBACK" for warning in response.warnings)


def test_openai_pipeline_missing_key_is_explicit_error(valid_input, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = generate_user_stories(
        valid_input,
        provider_mode="openai",
        model="gpt-5-mini",
    )
    assert response.status.value == "error"
    assert response.errors[0].code == "OPENAI_API_KEY_MISSING"
    assert response.generation.provider == "openai"


def test_openai_unfamiliar_business_uses_existing_contract(valid_input):
    unfamiliar = {
        **valid_input,
        "project_name": "Fictional Seed Library",
        "domain": "seed library lending",
        "business_brief": (
            "Fictional gardeners need to search a seed catalog and request a seed packet "
            "from the library. Staff need to mark a packet as available for pickup."
        ),
        "target_users": ["gardener", "library staff"],
        "desired_outcomes": ["gardeners can find suitable seeds"],
        "known_constraints": ["synthetic catalog only"],
    }
    response = generate_user_stories(unfamiliar, provider_mode="mock")
    assert response.status.value == "success"
    assert all(story.source_refs for story in response.stories)
