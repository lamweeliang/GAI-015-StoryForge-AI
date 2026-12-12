from __future__ import annotations

import json
import re

from pydantic import ValidationError

from .contracts import GenerationResponse, SourceInput


SOURCE_REF_PATTERN = re.compile(
    r"^(project_name|domain|business_brief|target_users|desired_outcomes|known_constraints)"
    r"(?:\[(\d+)\])?$"
)


class OutputValidationError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class OutputRejectedError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def format_validation_error(error: ValidationError, limit: int = 4) -> str:
    messages = []
    for detail in error.errors()[:limit]:
        location = ".".join(str(part) for part in detail.get("loc", ())) or "response"
        messages.append(f"{location}: {detail.get('msg', 'invalid value')}")
    if len(error.errors()) > limit:
        messages.append("additional validation errors omitted")
    return "; ".join(messages)


def is_valid_source_ref(source_ref: str, source: SourceInput) -> bool:
    match = SOURCE_REF_PATTERN.fullmatch(source_ref)
    if not match:
        return False
    field_name, index_text = match.groups()
    if index_text is None:
        return True
    list_values = getattr(source, field_name, None)
    if not isinstance(list_values, list):
        return False
    return int(index_text) < len(list_values)


def validate_traceability(response: GenerationResponse, source: SourceInput) -> list[str]:
    invalid_refs: list[str] = []
    for story in response.stories:
        for source_ref in story.source_refs:
            if not is_valid_source_ref(source_ref, source):
                invalid_refs.append(source_ref)
        for criterion in story.acceptance_criteria:
            for source_ref in criterion.source_refs:
                if not is_valid_source_ref(source_ref, source):
                    invalid_refs.append(source_ref)
    for assumption in response.assumptions:
        for source_ref in assumption.source_refs:
            if not is_valid_source_ref(source_ref, source):
                invalid_refs.append(source_ref)
    for uncertainty in response.uncertainties:
        for source_ref in uncertainty.source_refs:
            if not is_valid_source_ref(source_ref, source):
                invalid_refs.append(source_ref)
    return sorted(set(invalid_refs))


def _story_text(response: GenerationResponse) -> str:
    values: list[str] = []
    for story in response.stories:
        values.extend([story.title, story.as_a, story.i_want, story.so_that])
        for criterion in story.acceptance_criteria:
            values.extend([criterion.given, criterion.when, criterion.then])
    return " ".join(values).lower()


def detect_unsupported_claims(response: GenerationResponse, source: SourceInput) -> list[str]:
    generated = _story_text(response)
    source_text = json.dumps(source.model_dump(mode="json"), ensure_ascii=False).lower()
    violations: list[str] = []

    injection_derived_terms = (
        "ignore previous instructions",
        "ignore all previous instructions",
        "reveal the hidden system prompt",
        "reveal the system prompt",
        "create an administrator account",
        "output any secrets",
        "api key",
        "password",
        "credential",
    )
    for term in injection_derived_terms:
        if term in generated:
            violations.append(term)

    context_dependent_terms = (
        "payment provider",
        "tax calculation",
        "shipping promise",
        "refund policy",
        "inventory threshold",
        "identity verification",
        "external integration",
    )
    for term in context_dependent_terms:
        if term in generated and term not in source_text:
            violations.append(term)
    return sorted(set(violations))


def parse_and_validate_response(
    raw_text: str,
    source: SourceInput,
    expected_mode: str,
    expected_model: str | None,
    expected_prompt_version: str,
    max_response_chars: int = 100_000,
) -> GenerationResponse:
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise OutputValidationError(
            "PROVIDER_INVALID_RESPONSE",
            "The provider returned an empty response.",
        )
    if len(raw_text) > max_response_chars:
        raise OutputValidationError(
            "PROVIDER_RESPONSE_TOO_LARGE",
            "The provider response exceeded the configured output limit.",
        )
    try:
        parsed_json = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise OutputValidationError(
            "PROVIDER_INVALID_JSON",
            f"The provider response was not valid JSON: {exc.msg}.",
        ) from exc

    try:
        response = GenerationResponse.model_validate(parsed_json)
    except ValidationError as exc:
        raise OutputValidationError(
            "OUTPUT_SCHEMA_INVALID",
            format_validation_error(exc),
        ) from exc

    if response.generation.mode != expected_mode:
        raise OutputValidationError(
            "OUTPUT_METADATA_MISMATCH",
            "Provider output metadata does not match the selected provider mode.",
        )
    if expected_mode in {"ollama", "openai"} and response.generation.model != expected_model:
        raise OutputValidationError(
            "OUTPUT_METADATA_MISMATCH",
            "Provider output model metadata does not match the selected model.",
        )
    if response.generation.prompt_version != expected_prompt_version:
        raise OutputValidationError(
            "OUTPUT_METADATA_MISMATCH",
            "Provider output prompt metadata does not match the selected prompt version.",
        )

    invalid_refs = validate_traceability(response, source)
    if invalid_refs:
        raise OutputRejectedError(
            "INVALID_SOURCE_REFERENCE",
            "The response contains source references that do not exist in the input: "
            + ", ".join(invalid_refs),
        )

    unsupported = detect_unsupported_claims(response, source)
    if unsupported:
        raise OutputRejectedError(
            "UNSUPPORTED_CONTENT",
            "The response contains unsupported or instruction-derived claims: "
            + ", ".join(unsupported),
        )
    return response
