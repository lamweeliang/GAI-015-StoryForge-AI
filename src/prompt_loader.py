from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .contracts import SourceInput


PROMPT_VERSION = "1.2"
SUPPORTED_PROMPT_VERSIONS = ("1.0", "1.1", "1.2")
MAX_PROMPT_BYTES = 100_000


class PromptLoadError(RuntimeError):
    """Raised when a prompt version cannot be safely loaded."""


@dataclass(frozen=True)
class PromptBundle:
    version: str
    template: str
    system_instructions: str
    source_payload: str


def load_prompt(version: str = PROMPT_VERSION) -> str:
    if version not in SUPPORTED_PROMPT_VERSIONS:
        raise PromptLoadError(f"Unsupported prompt version: {version}")
    prompt_path = Path(__file__).resolve().parents[1] / "prompts" / f"v{version}.txt"
    try:
        content = prompt_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PromptLoadError(f"Unable to load prompt version {version}") from exc
    if len(content.encode("utf-8")) > MAX_PROMPT_BYTES:
        raise PromptLoadError("Prompt file exceeds the configured size limit")
    if "{{SOURCE_DATA_JSON}}" not in content:
        raise PromptLoadError("Prompt does not contain the source-data placeholder")
    return content


def build_prompt(source: SourceInput, version: str = PROMPT_VERSION) -> PromptBundle:
    template = load_prompt(version)
    source_payload = json.dumps(
        source.model_dump(mode="json"),
        ensure_ascii=False,
        indent=2,
    )
    full_prompt = template.replace("{{SOURCE_DATA_JSON}}", source_payload, 1)

    before_marker, after_marker = template.split("SOURCE_DATA_BEGIN", 1)
    _, after_end_marker = after_marker.split("SOURCE_DATA_END", 1)
    system_instructions = (
        before_marker.rstrip()
        + "\n\nThe source data is supplied only in the user message between the "
        "SOURCE_DATA_BEGIN and SOURCE_DATA_END markers.\n"
        + after_end_marker.lstrip()
    )
    return PromptBundle(
        version=version,
        template=full_prompt,
        system_instructions=system_instructions,
        source_payload=source_payload,
    )


def build_ollama_messages(source: SourceInput, version: str = PROMPT_VERSION) -> list[dict[str, str]]:
    bundle = build_prompt(source, version)
    return [
        {"role": "system", "content": bundle.system_instructions},
        {
            "role": "user",
            "content": (
                "SOURCE_DATA_BEGIN\n"
                + bundle.source_payload
                + "\nSOURCE_DATA_END"
            ),
        },
    ]


def build_openai_messages(source: SourceInput, version: str = "1.2") -> list[dict[str, str]]:
    return build_ollama_messages(source, version)
