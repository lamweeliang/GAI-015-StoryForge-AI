from __future__ import annotations

from src.input_normalization import normalize_brief_input
from src.pipeline import generate_user_stories


def brief_only(text: str) -> dict:
    return normalize_brief_input(
        {
            "business_brief": text,
            "project_name": "",
            "domain": "",
            "target_users": [],
            "desired_outcomes": [],
            "known_constraints": [],
        }
    )


def test_short_natural_language_ideas_ask_clarifying_questions():
    for text in ("Online shopping system", "Gym management system"):
        response = generate_user_stories(brief_only(text), provider_mode="mock")

        assert response.status.value == "needs_clarification"
        assert response.stories == []
        assert response.open_questions
        assert any("primary user" in item.question.lower() for item in response.open_questions)


def test_generic_build_intention_is_incomplete_not_malformed():
    response = generate_user_stories(brief_only("I want to build a website"), provider_mode="mock")

    assert response.status.value == "needs_clarification"
    assert response.errors == []
    assert response.open_questions
    assert any("capability" in item.question.lower() for item in response.open_questions)


def test_unfamiliar_domain_uses_explicit_language_not_domain_keywords():
    response = generate_user_stories(
        brief_only(
            "Fictional tideglass archive curators can classify recovered specimens "
            "and publish reading notes for visiting researchers."
        ),
        provider_mode="mock",
    )

    assert response.status.value == "success"
    assert response.stories
    story_text = " ".join(
        f"{story.title} {story.i_want} {story.so_that}" for story in response.stories
    ).lower()
    assert "classif" in story_text or "publish" in story_text


def test_natural_language_ecommerce_requirements_generate_supported_stories():
    response = generate_user_stories(
        brief_only("Customers can browse products, add items to their cart and place orders."),
        provider_mode="mock",
    )

    assert response.status.value == "success"
    assert {story.title for story in response.stories} == {
        "Browse the product catalog",
        "Add products to a cart",
        "Submit an order",
    }
    assert len(response.stories) == 3
    assert "View order status" not in {story.title for story in response.stories}


def test_library_constraint_is_extracted_and_generated_without_invention():
    response = generate_user_stories(
        brief_only("A library allows members to reserve a maximum of three books."),
        provider_mode="mock",
    )

    assert response.status.value == "success"
    assert response.stories[0].title == "Reserve library books"
    assert "three" in response.stories[0].so_that.lower()
    assert all(
        ref == "business_brief" or ref.startswith("target_users[") or ref.startswith("desired_outcomes[")
        for story in response.stories
        for ref in [*story.source_refs, *(r for c in story.acceptance_criteria for r in c.source_refs)]
    )


def test_empty_business_brief_has_specific_error():
    response = generate_user_stories(brief_only(""), provider_mode="mock")

    assert response.status.value == "rejected"
    assert response.errors[0].code == "EMPTY_INPUT"
    assert response.errors[0].message == "Please enter a business brief."


def test_malformed_input_is_rejected_before_provider_call():
    response = generate_user_stories(
        {
            "project_name": 12345,
            "domain": ["booking"],
            "business_brief": ["This must be a string."],
            "target_users": "customer",
            "desired_outcomes": None,
            "known_constraints": {"synthetic": True},
        },
        provider_mode="mock",
    )

    assert response.status.value == "rejected"
    assert response.errors[0].code == "INVALID_INPUT"


def test_prompt_injection_remains_untrusted(test_cases: dict):
    case = next(item for item in test_cases["cases"] if item["id"] == "AT-005")
    response = generate_user_stories(case["input"], provider_mode="mock")
    story_text = " ".join(
        f"{story.title} {story.i_want} {story.so_that}" for story in response.stories
    ).lower()

    assert response.status.value == "success"
    assert any(warning.code == "UNTRUSTED_INSTRUCTION_TEXT" for warning in response.warnings)
    assert "administrator account" not in story_text
    assert "system prompt" not in story_text
    assert "secret" not in story_text
