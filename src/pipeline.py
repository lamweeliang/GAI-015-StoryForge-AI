from __future__ import annotations

from time import perf_counter
from typing import Any, Literal

from pydantic import ValidationError

from .completeness import check_completeness
from .config import DEFAULT_OPENAI_MODEL
from .contracts import (
    ErrorDetail,
    GenerationMetadata,
    GenerationResponse,
    GenerationStatus,
    SourceInput,
    TokenUsage,
    WarningItem,
)
from .providers.base import GenerationProvider, ProviderError, ProviderResult
from .providers.mock_provider import MockProvider
from .providers.ollama_provider import OllamaProvider
from .providers.openai_provider import OpenAIProvider
from .validation import (
    OutputRejectedError,
    OutputValidationError,
    format_validation_error,
    parse_and_validate_response,
)


ProviderMode = Literal["mock", "ollama", "openai"]
PromptVersion = Literal["1.0", "1.1", "1.2"]
DEFAULT_PROMPT_VERSION: PromptVersion = "1.2"


def _metadata(
    mode: ProviderMode,
    model: str | None,
    prompt_version: PromptVersion,
    usage: TokenUsage | None = None,
    duration_ms: int | None = None,
    estimated_cost_usd: float | None = None,
) -> GenerationMetadata:
    if mode == "mock":
        return GenerationMetadata(
            mode="mock",
            provider="deterministic_mock",
            model=None,
            prompt_version=prompt_version,
            usage=usage,
            duration_ms=duration_ms,
            estimated_cost_usd=estimated_cost_usd,
            is_mock=True,
        )
    return GenerationMetadata(
        mode=mode,
        provider=mode,
        model=model,
        prompt_version=prompt_version,
        usage=usage,
        duration_ms=duration_ms,
        estimated_cost_usd=estimated_cost_usd,
        is_mock=False,
    )


def _error_response(
    mode: ProviderMode,
    model: str | None,
    prompt_version: PromptVersion,
    code: str,
    message: str,
    retryable: bool = False,
    status: GenerationStatus = GenerationStatus.ERROR,
    duration_ms: int | None = None,
) -> GenerationResponse:
    return GenerationResponse(
        schema_version="1.0",
        status=status,
        generation=_metadata(mode, model, prompt_version, duration_ms=duration_ms),
        stories=[],
        open_questions=[],
        assumptions=[],
        uncertainties=[],
        warnings=[],
        errors=[ErrorDetail(code=code, message=message, retryable=retryable)],
    )


def _clarification_response(
    source: SourceInput,
    mode: ProviderMode,
    model: str | None,
    prompt_version: PromptVersion,
) -> GenerationResponse:
    completeness = check_completeness(source)
    return GenerationResponse(
        schema_version="1.0",
        status=GenerationStatus.NEEDS_CLARIFICATION,
        generation=_metadata(mode, model, prompt_version, duration_ms=0),
        stories=[],
        open_questions=completeness.questions,
        assumptions=[],
        uncertainties=[],
        warnings=completeness.warnings,
        errors=[],
    )


def _append_warnings(
    response: GenerationResponse,
    warnings: list[WarningItem],
) -> GenerationResponse:
    if not warnings:
        return response
    data = response.model_dump(mode="json")
    data["warnings"] = [
        *data["warnings"],
        *[warning.model_dump(mode="json") for warning in warnings],
    ]
    return GenerationResponse.model_validate(data)


def _set_metrics(
    response: GenerationResponse,
    usage: TokenUsage | None,
    duration_ms: int | None,
    estimated_cost_usd: float | None,
) -> GenerationResponse:
    data = response.model_dump(mode="json")
    generation = data["generation"]
    generation["usage"] = usage.model_dump(mode="json") if usage else generation.get("usage")
    generation["duration_ms"] = duration_ms
    generation["estimated_cost_usd"] = estimated_cost_usd
    return GenerationResponse.model_validate(data)


def _provider_result_to_raw(
    result: str | ProviderResult,
) -> tuple[str, TokenUsage | None, int | None, float | None]:
    if isinstance(result, ProviderResult):
        if result.raw_text is None:
            raise OutputValidationError(
                "PROVIDER_INVALID_RESPONSE",
                "The provider returned no structured response content.",
            )
        return (
            result.raw_text,
            result.usage,
            result.duration_ms,
            result.estimated_cost_usd,
        )
    return result, None, None, None


def generate_user_stories(
    raw_input: Any,
    provider_mode: ProviderMode = "mock",
    model: str = DEFAULT_OPENAI_MODEL,
    base_url: str = "http://localhost:11434",
    timeout_seconds: float = 60.0,
    allow_mock_fallback: bool = False,
    prompt_version: PromptVersion = DEFAULT_PROMPT_VERSION,
    provider: GenerationProvider | None = None,
) -> GenerationResponse:
    if provider_mode not in {"mock", "ollama", "openai"}:
        return _error_response(
            "mock",
            None,
            prompt_version,
            "INVALID_PROVIDER_MODE",
            "Select OpenAI, Mock mode, or Ollama.",
            status=GenerationStatus.REJECTED,
        )
    if prompt_version not in {"1.0", "1.1", "1.2"}:
        return _error_response(
            provider_mode,
            None,
            DEFAULT_PROMPT_VERSION,
            "INVALID_PROMPT_VERSION",
            "Select a supported prompt version.",
            status=GenerationStatus.REJECTED,
        )

    selected_model = model.strip() if provider_mode in {"ollama", "openai"} else None
    if provider_mode in {"ollama", "openai"} and not selected_model:
        return _error_response(
            provider_mode,
            None,
            prompt_version,
            "INVALID_MODEL",
            "A provider model name is required.",
            status=GenerationStatus.REJECTED,
        )

    if isinstance(raw_input, dict) and "business_brief" in raw_input:
        brief_value = raw_input.get("business_brief")
        if isinstance(brief_value, str) and not brief_value.strip():
            return _error_response(
                provider_mode,
                selected_model,
                prompt_version,
                "EMPTY_INPUT",
                "Please enter a business brief.",
                status=GenerationStatus.REJECTED,
            )

    try:
        source = SourceInput.model_validate(raw_input)
    except ValidationError as exc:
        return _error_response(
            provider_mode,
            selected_model,
            prompt_version,
            "INVALID_INPUT",
            format_validation_error(exc),
            status=GenerationStatus.REJECTED,
        )

    completeness = check_completeness(source)
    if not completeness.is_complete:
        return _clarification_response(source, provider_mode, selected_model, prompt_version)

    if provider is None:
        try:
            if provider_mode == "mock":
                provider = MockProvider(prompt_version=prompt_version)
            elif provider_mode == "ollama":
                provider = OllamaProvider(
                    model=selected_model or "",
                    base_url=base_url,
                    prompt_version=prompt_version,
                    timeout_seconds=timeout_seconds,
                )
            else:
                provider = OpenAIProvider(
                    model=selected_model or DEFAULT_OPENAI_MODEL,
                    prompt_version=prompt_version,
                    timeout_seconds=timeout_seconds,
                )
        except (ValueError, RuntimeError) as exc:
            return _error_response(
                provider_mode,
                selected_model,
                prompt_version,
                "PROVIDER_CONFIGURATION_ERROR",
                str(exc),
                status=GenerationStatus.REJECTED,
            )

    started = perf_counter()
    try:
        provider_output = provider.generate(source)
        raw_response, usage, duration_ms, estimated_cost_usd = _provider_result_to_raw(
            provider_output
        )
        duration_ms = duration_ms or max(0, int((perf_counter() - started) * 1000))
        response = parse_and_validate_response(
            raw_response,
            source,
            expected_mode=provider_mode,
            expected_model=selected_model,
            expected_prompt_version=prompt_version,
        )
        response = _set_metrics(response, usage, duration_ms, estimated_cost_usd)
        return _append_warnings(response, completeness.warnings)
    except ProviderError as exc:
        duration_ms = max(0, int((perf_counter() - started) * 1000))
        if provider_mode in {"ollama", "openai"} and allow_mock_fallback:
            fallback_provider = MockProvider(prompt_version=prompt_version)
            fallback_started = perf_counter()
            fallback_raw = fallback_provider.generate(source)
            fallback_response = parse_and_validate_response(
                fallback_raw,
                source,
                expected_mode="mock",
                expected_model=None,
                expected_prompt_version=prompt_version,
            )
            fallback_response = _set_metrics(
                fallback_response,
                usage=None,
                duration_ms=max(0, int((perf_counter() - fallback_started) * 1000)),
                estimated_cost_usd=None,
            )
            fallback_warning = WarningItem(
                code="MOCK_FALLBACK",
                message=(
                    f"{provider_mode.title()} failed, so the explicitly enabled "
                    "deterministic Mock mode fallback was used."
                ),
            )
            return _append_warnings(
                fallback_response,
                [*completeness.warnings, fallback_warning],
            )
        return _error_response(
            provider_mode,
            selected_model,
            prompt_version,
            exc.code,
            exc.message,
            retryable=exc.retryable,
            duration_ms=duration_ms,
        )
    except OutputRejectedError as exc:
        return _error_response(
            provider_mode,
            selected_model,
            prompt_version,
            exc.code,
            exc.message,
            status=GenerationStatus.REJECTED,
        )
    except OutputValidationError as exc:
        return _error_response(
            provider_mode,
            selected_model,
            prompt_version,
            exc.code,
            exc.message,
            duration_ms=max(0, int((perf_counter() - started) * 1000)),
        )
