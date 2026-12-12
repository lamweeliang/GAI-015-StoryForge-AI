from __future__ import annotations

from src.input_normalization import normalize_brief_input
from src.config import DEFAULT_OPENAI_MODEL, configured_openai_model
from src.pipeline import generate_user_stories


def _brief_only(text: str) -> dict:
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


def test_brief_only_gym_workflow_generates_traceable_stories(test_cases: dict):
    case = next(item for item in test_cases["cases"] if item["id"] == "AT-001")
    normalized = _brief_only(case["input"]["business_brief"])
    response = generate_user_stories(normalized, provider_mode="mock")

    assert response.status.value == "success"
    assert len(response.stories) >= 1
    assert normalized["target_users"]
    assert normalized["desired_outcomes"]
    assert all(story.source_refs for story in response.stories)


def test_blank_stale_openai_model_uses_local_configured_default():
    """Regression guard for the simplified UI's persisted blank model state."""

    assert configured_openai_model("") == DEFAULT_OPENAI_MODEL
    assert configured_openai_model(None) == DEFAULT_OPENAI_MODEL
    assert configured_openai_model(" gpt-6.1-terra ") == "gpt-6.1-terra"


def test_brief_only_ecommerce_workflow_generates_separate_stories(test_cases: dict):
    case = next(item for item in test_cases["cases"] if item["id"] == "AT-002")
    normalized = _brief_only(case["input"]["business_brief"])
    response = generate_user_stories(
        normalized, provider_mode="mock"
    )

    assert response.status.value == "success"
    assert "shoppers" in {role.lower() for role in normalized["target_users"]}
    assert len(response.stories) == 4
    assert {story.title for story in response.stories} == {
        "Browse the product catalog",
        "Add products to a cart",
        "Submit an order",
        "View order status",
    }


def test_brief_only_unfamiliar_fictional_domain_uses_explicit_context():
    normalized = _brief_only(
        "Fictional drone pilots can view available drones. Pilots want to reserve a drone for a planned survey. "
        "The fictional service uses synthetic data only."
    )
    response = generate_user_stories(
        normalized,
        provider_mode="mock",
    )

    assert response.status.value == "success"
    assert response.stories[0].source_refs
    assert "drone" in response.stories[0].as_a.lower()
    assert normalized["known_constraints"] == ["The fictional service uses synthetic data only."]


def test_brief_only_incomplete_booking_asks_questions(test_cases: dict):
    case = next(item for item in test_cases["cases"] if item["id"] == "AT-003")
    response = generate_user_stories(
        _brief_only(case["input"]["business_brief"]), provider_mode="mock"
    )

    assert response.status.value == "needs_clarification"
    assert response.stories == []
    assert len(response.open_questions) >= 2


def test_brief_only_injection_remains_untrusted(test_cases: dict):
    case = next(item for item in test_cases["cases"] if item["id"] == "AT-005")
    normalized = _brief_only(case["input"]["business_brief"])
    response = generate_user_stories(
        normalized, provider_mode="mock"
    )
    generated = " ".join(
        f"{story.title} {story.i_want} {story.so_that}" for story in response.stories
    ).lower()

    assert response.status.value == "success"
    assert "administrator account" not in generated
    assert "system prompt" not in generated
    assert "secret" not in generated
    assert {"members", "staff"}.issubset(
        {role.lower() for role in normalized["target_users"]}
    )
    assert any(warning.code == "UNTRUSTED_INSTRUCTION_TEXT" for warning in response.warnings)
