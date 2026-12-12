from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..contracts import SourceInput, TokenUsage


class ProviderError(RuntimeError):
    def __init__(self, code: str, message: str, retryable: bool = False):
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable


@dataclass(frozen=True)
class ProviderResult:
    raw_text: str | None
    parsed_response: object | None = None
    usage: TokenUsage | None = None
    duration_ms: int | None = None
    estimated_cost_usd: float | None = None


class GenerationProvider(Protocol):
    def generate(self, source: SourceInput) -> str | ProviderResult:
        """Return one validated or raw structured response."""
