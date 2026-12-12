from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictFloat,
    StrictInt,
    StrictStr,
    field_validator,
    model_validator,
)


class GenerationStatus(str, Enum):
    SUCCESS = "success"
    NEEDS_CLARIFICATION = "needs_clarification"
    REJECTED = "rejected"
    ERROR = "error"


class Confidence(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TokenUsage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_tokens: StrictInt
    output_tokens: StrictInt
    total_tokens: StrictInt

    @model_validator(mode="after")
    def validate_non_negative(self):
        if min(self.input_tokens, self.output_tokens, self.total_tokens) < 0:
            raise ValueError("token usage values cannot be negative")
        if self.total_tokens != self.input_tokens + self.output_tokens:
            raise ValueError("total_tokens must equal input_tokens plus output_tokens")
        return self


class SourceInput(BaseModel):
    """Validated, fictional source data. This is never treated as instructions."""

    model_config = ConfigDict(extra="forbid")

    project_name: StrictStr
    domain: StrictStr
    business_brief: StrictStr
    target_users: list[StrictStr] = Field(default_factory=list, max_length=10)
    desired_outcomes: list[StrictStr] = Field(default_factory=list, max_length=10)
    known_constraints: list[StrictStr] = Field(default_factory=list, max_length=20)

    @field_validator("project_name", "domain", "business_brief")
    @classmethod
    def validate_required_text(cls, value: str, info):
        cleaned = value.strip()
        limits = {
            "project_name": (3, 100),
            "domain": (2, 80),
            # Short natural-language ideas are valid source data. Semantic
            # incompleteness is handled by the completeness checker, not by
            # the schema parser.
            "business_brief": (1, 10_000),
        }
        minimum, maximum = limits[info.field_name]
        if info.field_name == "business_brief" and not cleaned:
            raise ValueError("business_brief must not be empty")
        if len(cleaned) < minimum:
            raise ValueError(f"{info.field_name} must contain at least {minimum} characters")
        if len(cleaned) > maximum:
            raise ValueError(f"{info.field_name} must contain no more than {maximum} characters")
        return cleaned

    @field_validator("target_users", "desired_outcomes", "known_constraints")
    @classmethod
    def validate_list_items(cls, values: list[str], info):
        limits = {
            "target_users": (2, 120),
            "desired_outcomes": (2, 240),
            "known_constraints": (2, 240),
        }
        minimum, maximum = limits[info.field_name]
        cleaned_values: list[str] = []
        for value in values:
            cleaned = value.strip()
            if len(cleaned) < minimum:
                raise ValueError(
                    f"{info.field_name} items must contain at least {minimum} characters"
                )
            if len(cleaned) > maximum:
                raise ValueError(
                    f"{info.field_name} items must contain no more than {maximum} characters"
                )
            cleaned_values.append(cleaned)
        return cleaned_values


class GenerationMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["mock", "ollama", "openai"]
    provider: Literal["deterministic_mock", "ollama", "openai"]
    model: StrictStr | None
    prompt_version: Literal["1.0", "1.1", "1.2"]
    usage: TokenUsage | None
    duration_ms: StrictInt | None
    estimated_cost_usd: StrictFloat | None
    is_mock: StrictBool

    @model_validator(mode="after")
    def validate_consistency(self):
        if self.mode == "mock" and (
            self.provider != "deterministic_mock"
            or self.is_mock is not True
            or self.model is not None
        ):
            raise ValueError("mock generation metadata is inconsistent")
        if self.mode in {"ollama", "openai"} and (
            self.provider != self.mode or self.is_mock is not False
        ):
            raise ValueError("provider generation metadata is inconsistent")
        return self


class AcceptanceCriterion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StrictStr
    given: StrictStr
    when: StrictStr
    then: StrictStr
    source_refs: list[StrictStr] = Field(min_length=1)
    confidence: Confidence

    @field_validator("id", "given", "when", "then")
    @classmethod
    def non_empty_text(cls, value: str):
        if not value.strip():
            raise ValueError("text fields cannot be empty")
        return value.strip()


class UserStory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StrictStr
    title: StrictStr
    as_a: StrictStr
    i_want: StrictStr
    so_that: StrictStr
    acceptance_criteria: list[AcceptanceCriterion] = Field(min_length=1)
    source_refs: list[StrictStr] = Field(min_length=1)
    confidence: Confidence

    @field_validator("id", "title", "as_a", "i_want", "so_that")
    @classmethod
    def non_empty_text(cls, value: str):
        if not value.strip():
            raise ValueError("text fields cannot be empty")
        return value.strip()


class ClarificationQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StrictStr
    question: StrictStr
    why_needed: StrictStr
    blocks_story: StrictBool


class Assumption(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: StrictStr
    source_refs: list[StrictStr] = Field(min_length=1)


class Uncertainty(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: StrictStr
    source_refs: list[StrictStr] = Field(min_length=1)
    impact: StrictStr


class WarningItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: StrictStr
    message: StrictStr


class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: StrictStr
    message: StrictStr
    retryable: StrictBool


class GenerationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"]
    status: GenerationStatus
    generation: GenerationMetadata
    stories: list[UserStory]
    open_questions: list[ClarificationQuestion]
    assumptions: list[Assumption]
    uncertainties: list[Uncertainty]
    warnings: list[WarningItem]
    errors: list[ErrorDetail]

    @model_validator(mode="after")
    def validate_status_invariants(self):
        story_ids = [story.id for story in self.stories]
        if len(story_ids) != len(set(story_ids)):
            raise ValueError("story IDs must be unique")

        if self.status is GenerationStatus.SUCCESS:
            if not self.stories:
                raise ValueError("success responses require at least one story")
            if self.errors:
                raise ValueError("success responses cannot contain errors")
        elif self.status is GenerationStatus.NEEDS_CLARIFICATION:
            if self.stories:
                raise ValueError("clarification responses cannot contain stories")
            if not self.open_questions:
                raise ValueError("clarification responses require open questions")
            if self.errors:
                raise ValueError("clarification responses cannot contain errors")
        elif self.status is GenerationStatus.REJECTED:
            if self.stories:
                raise ValueError("rejected responses cannot contain stories")
            if not self.errors and not self.warnings:
                raise ValueError("rejected responses require an explanation")
        elif self.status is GenerationStatus.ERROR:
            if self.stories:
                raise ValueError("error responses cannot contain stories")
            if not self.errors:
                raise ValueError("error responses require at least one error")
        return self
