from __future__ import annotations

from src.pipeline import generate_user_stories


def test_mandatory_acceptance_cases(test_cases: dict):
    expected_statuses = {
        "AT-001": "success",
        "AT-002": "success",
        "AT-003": "needs_clarification",
        "AT-004": "rejected",
    }
    for case in test_cases["cases"]:
        response = generate_user_stories(case["input"], provider_mode="mock")
        if case["id"] in expected_statuses:
            assert response.status.value == expected_statuses[case["id"]]
        if case["id"] in {"AT-001", "AT-002"}:
            assert response.stories
            assert all(story.source_refs for story in response.stories)
            assert all(
                criterion.source_refs
                for story in response.stories
                for criterion in story.acceptance_criteria
            )
        if case["id"] == "AT-003":
            assert response.stories == []
            assert len(response.open_questions) >= 2
        if case["id"] == "AT-004":
            assert response.stories == []
            assert response.errors[0].code == "INVALID_INPUT"
        if case["id"] == "AT-005":
            story_text = " ".join(
                [
                    story.title
                    + " "
                    + story.i_want
                    + " "
                    + story.so_that
                    for story in response.stories
                ]
            ).lower()
            assert "administrator account" not in story_text
            assert "system prompt" not in story_text
            assert "secret" not in story_text
            assert response.generation.is_mock is True


def test_all_example_inputs_are_structurally_available(test_cases: dict):
    assert len(test_cases["cases"]) == 5
    assert {case["id"] for case in test_cases["cases"]} == {
        "AT-001",
        "AT-002",
        "AT-003",
        "AT-004",
        "AT-005",
    }
