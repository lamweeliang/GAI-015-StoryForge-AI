from __future__ import annotations

from .contracts import GenerationResponse, SourceInput


def export_json(response: GenerationResponse) -> str:
    return response.model_dump_json(indent=2)


def _md_text(value: str) -> str:
    return value.replace("\r", " ").replace("\n", " ")


def export_markdown(response: GenerationResponse, source: SourceInput | None = None) -> str:
    lines = [
        "# GAI-015 — Generated User Stories",
        "",
        f"- Status: {_md_text(response.status.value)}",
        f"- Provider mode: {_md_text(response.generation.mode)}",
        f"- Provider: {_md_text(response.generation.provider)}",
        f"- Model: {_md_text(response.generation.model or 'n/a')}",
        f"- Prompt version: {_md_text(response.generation.prompt_version)}",
        f"- Mock result: {_md_text(str(response.generation.is_mock))}",
        "",
    ]
    if source is not None:
        lines.extend(
            [
                "## Source brief",
                "",
                f"**Project:** {_md_text(source.project_name)}",
                f"**Domain:** {_md_text(source.domain)}",
                "",
            ]
        )

    if response.stories:
        lines.extend(["## User stories", ""])
        for story in response.stories:
            lines.extend(
                [
                    f"### {_md_text(story.id)} — {_md_text(story.title)}",
                    "",
                    f"- As a: {_md_text(story.as_a)}",
                    f"- I want: {_md_text(story.i_want)}",
                    f"- So that: {_md_text(story.so_that)}",
                    f"- Confidence: {_md_text(story.confidence.value)}",
                    f"- Source references: {_md_text(', '.join(story.source_refs))}",
                    "",
                    "#### Acceptance criteria",
                    "",
                ]
            )
            for criterion in story.acceptance_criteria:
                lines.extend(
                    [
                        f"1. **{_md_text(criterion.id)}**",
                        f"   - Given: {_md_text(criterion.given)}",
                        f"   - When: {_md_text(criterion.when)}",
                        f"   - Then: {_md_text(criterion.then)}",
                        f"   - Source references: {_md_text(', '.join(criterion.source_refs))}",
                        "",
                    ]
                )

    if response.open_questions:
        lines.extend(["## Clarification questions", ""])
        for question in response.open_questions:
            lines.append(f"- **{_md_text(question.id)}:** {_md_text(question.question)}")
            lines.append(f"  - Why needed: {_md_text(question.why_needed)}")
        lines.append("")

    if response.uncertainties:
        lines.extend(["## Uncertainties", ""])
        for uncertainty in response.uncertainties:
            lines.append(
                f"- {_md_text(uncertainty.text)} "
                f"(impact: {_md_text(uncertainty.impact)})"
            )
        lines.append("")

    if response.warnings:
        lines.extend(["## Warnings", ""])
        for warning in response.warnings:
            lines.append(f"- **{_md_text(warning.code)}:** {_md_text(warning.message)}")
        lines.append("")

    if response.errors:
        lines.extend(["## Errors", ""])
        for error in response.errors:
            lines.append(f"- **{_md_text(error.code)}:** {_md_text(error.message)}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"
