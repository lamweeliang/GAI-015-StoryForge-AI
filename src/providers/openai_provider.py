from __future__ import annotations

from time import perf_counter

from openai import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    OpenAI,
    RateLimitError,
)

from ..config import (
    DEFAULT_OPENAI_MAX_OUTPUT_TOKENS,
    DEFAULT_OPENAI_MAX_RETRIES,
    DEFAULT_OPENAI_TIMEOUT_SECONDS,
    get_openai_api_key,
)
from ..contracts import GenerationResponse, SourceInput, TokenUsage
from ..prompt_loader import build_openai_messages
from .base import ProviderError, ProviderResult


OPENAI_MODEL_PRICING_USD_PER_MILLION: dict[str, tuple[float, float]] = {
    "gpt-5-mini": (0.25, 2.00),
    "gpt-5-mini-2025-08-07": (0.25, 2.00),
}


class OpenAIProvider:
    """OpenAI Responses API adapter using Pydantic Structured Outputs."""

    def __init__(
        self,
        model: str = "gpt-5-mini",
        prompt_version: str = "1.2",
        timeout_seconds: float = DEFAULT_OPENAI_TIMEOUT_SECONDS,
        max_output_tokens: int = DEFAULT_OPENAI_MAX_OUTPUT_TOKENS,
        max_retries: int = DEFAULT_OPENAI_MAX_RETRIES,
        api_key: str | None = None,
        client: OpenAI | None = None,
    ):
        self.model = model.strip()
        self.prompt_version = prompt_version
        self.timeout_seconds = timeout_seconds
        self.max_output_tokens = max_output_tokens
        self.max_retries = max_retries
        self.api_key = api_key if api_key is not None else get_openai_api_key()
        self.client = client
        if not self.model:
            raise ValueError("An OpenAI model name is required")
        if self.max_output_tokens < 256 or self.max_output_tokens > 8_000:
            raise ValueError("OpenAI max output tokens must be between 256 and 8000")
        if self.max_retries < 0 or self.max_retries > 2:
            raise ValueError("OpenAI max retries must be between 0 and 2")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def _client(self) -> OpenAI:
        if not self.api_key:
            raise ProviderError(
                "OPENAI_API_KEY_MISSING",
                "OpenAI API key is not configured. Add it to the local .env file.",
                retryable=False,
            )
        if self.client is None:
            self.client = OpenAI(
                api_key=self.api_key,
                timeout=self.timeout_seconds,
                max_retries=self.max_retries,
            )
        return self.client

    @staticmethod
    def _usage(response: object) -> TokenUsage | None:
        usage = getattr(response, "usage", None)
        if usage is None:
            return None
        input_tokens = getattr(usage, "input_tokens", None)
        output_tokens = getattr(usage, "output_tokens", None)
        total_tokens = getattr(usage, "total_tokens", None)
        if not all(isinstance(value, int) for value in (input_tokens, output_tokens, total_tokens)):
            return None
        return TokenUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
        )

    def _estimate_cost(self, usage: TokenUsage | None) -> float | None:
        if usage is None:
            return None
        rates = OPENAI_MODEL_PRICING_USD_PER_MILLION.get(self.model)
        if rates is None:
            return None
        input_rate, output_rate = rates
        return round(
            (usage.input_tokens / 1_000_000 * input_rate)
            + (usage.output_tokens / 1_000_000 * output_rate),
            8,
        )

    @staticmethod
    def _refusal_text(response: object) -> str | None:
        for output_item in getattr(response, "output", []) or []:
            for content_item in getattr(output_item, "content", []) or []:
                if getattr(content_item, "type", None) == "refusal":
                    return str(getattr(content_item, "refusal", "The model refused the request."))
        return None

    def _normalize_response(
        self,
        response: object,
        duration_ms: int,
        usage: TokenUsage | None,
    ) -> GenerationResponse:
        parsed = getattr(response, "output_parsed", None)
        if not isinstance(parsed, GenerationResponse):
            raise ProviderError(
                "OPENAI_INVALID_STRUCTURED_OUTPUT",
                "OpenAI returned no valid structured user-story response.",
                retryable=False,
            )

        data = parsed.model_dump(mode="json")
        data["generation"] = {
            "mode": "openai",
            "provider": "openai",
            "model": self.model,
            "prompt_version": self.prompt_version,
            "usage": usage.model_dump(mode="json") if usage else None,
            "duration_ms": duration_ms,
            "estimated_cost_usd": self._estimate_cost(usage),
            "is_mock": False,
        }
        return GenerationResponse.model_validate(data)

    def generate(self, source: SourceInput) -> ProviderResult:
        client = self._client()
        started = perf_counter()
        try:
            response = client.responses.parse(
                model=self.model,
                input=build_openai_messages(source, self.prompt_version),
                text_format=GenerationResponse,
                max_output_tokens=self.max_output_tokens,
            )
        except AuthenticationError as exc:
            raise ProviderError(
                "OPENAI_AUTHENTICATION_ERROR",
                "OpenAI rejected the API key. Check the local .env configuration.",
                retryable=False,
            ) from exc
        except RateLimitError as exc:
            raise ProviderError(
                "OPENAI_RATE_LIMITED",
                "OpenAI rate limit reached. Wait before trying again.",
                retryable=True,
            ) from exc
        except APITimeoutError as exc:
            raise ProviderError(
                "OPENAI_TIMEOUT",
                "The OpenAI request exceeded the configured timeout.",
                retryable=True,
            ) from exc
        except APIConnectionError as exc:
            raise ProviderError(
                "OPENAI_CONNECTION_ERROR",
                "The application could not connect to the OpenAI API.",
                retryable=True,
            ) from exc
        except BadRequestError as exc:
            raise ProviderError(
                "OPENAI_BAD_REQUEST",
                "OpenAI rejected the request. Check model availability and request configuration.",
                retryable=False,
            ) from exc
        except APIStatusError as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code == 402:
                code = "OPENAI_INSUFFICIENT_CREDITS"
                message = "OpenAI reported insufficient credits or billing access."
                retryable = False
            elif status_code == 429:
                code = "OPENAI_RATE_LIMITED"
                message = "OpenAI rate limit reached. Wait before trying again."
                retryable = True
            elif status_code in {401, 403}:
                code = "OPENAI_AUTHENTICATION_ERROR"
                message = "OpenAI rejected the API credentials or account access."
                retryable = False
            else:
                code = "OPENAI_API_ERROR"
                message = "OpenAI returned an API error. Check account status and model configuration."
                retryable = False
            raise ProviderError(code, message, retryable=retryable) from exc
        except APIError as exc:
            raise ProviderError(
                "OPENAI_API_ERROR",
                "OpenAI returned an API error.",
                retryable=False,
            ) from exc
        except Exception as exc:
            raise ProviderError(
                "OPENAI_PROVIDER_ERROR",
                "The OpenAI provider failed unexpectedly.",
                retryable=False,
            ) from exc

        duration_ms = max(0, int((perf_counter() - started) * 1000))
        refusal = self._refusal_text(response)
        if refusal:
            raise ProviderError(
                "OPENAI_REFUSAL",
                "OpenAI refused to generate the requested content.",
                retryable=False,
            )
        if getattr(response, "status", None) not in {None, "completed"}:
            raise ProviderError(
                "OPENAI_INCOMPLETE_RESPONSE",
                "OpenAI returned an incomplete response.",
                retryable=True,
            )
        usage = self._usage(response)
        parsed_response = self._normalize_response(response, duration_ms, usage)
        return ProviderResult(
            raw_text=parsed_response.model_dump_json(),
            parsed_response=parsed_response,
            usage=usage,
            duration_ms=duration_ms,
            estimated_cost_usd=self._estimate_cost(usage),
        )
