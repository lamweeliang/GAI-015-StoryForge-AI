from __future__ import annotations

import json

from ..contracts import (
    AcceptanceCriterion,
    Confidence,
    GenerationMetadata,
    GenerationResponse,
    SourceInput,
    UserStory,
)


class MockProvider:
    """Deterministic provider used for development, demos, and automated tests."""

    def __init__(self, prompt_version: str = "1.2"):
        self.prompt_version = prompt_version

    def _metadata(self) -> GenerationMetadata:
        return GenerationMetadata(
            mode="mock",
            provider="deterministic_mock",
            model=None,
            prompt_version=self.prompt_version,
            usage=None,
            duration_ms=None,
            estimated_cost_usd=None,
            is_mock=True,
        )

    @staticmethod
    def _actor_phrase(value: str) -> str:
        """Keep deterministic Mock statements grammatical without adding facts."""
        actor = " ".join(value.strip().split())
        lowered = actor.lower()
        if lowered == "front desk staff":
            return "front desk staff member"
        if lowered.endswith(" members"):
            return actor[:-1]
        if lowered.endswith(" shoppers"):
            return actor[:-1]
        if lowered.endswith("s") and not lowered.endswith("ss"):
            return actor[:-1]
        return actor

    @staticmethod
    def _gym_stories(source: SourceInput) -> list[UserStory]:
        member_ref = "target_users[0]"
        staff_ref = "target_users[1]" if len(source.target_users) > 1 else "target_users[0]"
        outcome_ref = "desired_outcomes[0]"
        second_outcome_ref = (
            "desired_outcomes[1]"
            if len(source.desired_outcomes) > 1
            else outcome_ref
        )
        return [
            UserStory(
                id="US-001",
                title="View membership status",
                as_a=MockProvider._actor_phrase(source.target_users[0]),
                i_want="to view whether my membership is active",
                so_that="I can understand my membership status",
                acceptance_criteria=[
                    AcceptanceCriterion(
                        id="AC-001",
                        given="a member has a membership record",
                        when="the member opens the membership status view",
                        then="the current membership status is displayed",
                        source_refs=["business_brief", member_ref, outcome_ref],
                        confidence=Confidence.HIGH,
                    )
                ],
                source_refs=["business_brief", member_ref, outcome_ref],
                confidence=Confidence.HIGH,
            ),
            UserStory(
                id="US-002",
                title="Record a membership renewal",
                as_a=MockProvider._actor_phrase(
                    source.target_users[1] if len(source.target_users) > 1 else source.target_users[0]
                ),
                i_want="to record a renewal against a member record",
                so_that="renewals are recorded consistently",
                acceptance_criteria=[
                    AcceptanceCriterion(
                        id="AC-002",
                        given="a staff member has a member record",
                        when="the staff member records a renewal",
                        then="the renewal is recorded against that member record",
                        source_refs=["business_brief", staff_ref, second_outcome_ref],
                        confidence=Confidence.HIGH,
                    )
                ],
                source_refs=["business_brief", staff_ref, second_outcome_ref],
                confidence=Confidence.HIGH,
            ),
        ]

    @staticmethod
    def _ecommerce_stories(source: SourceInput) -> list[UserStory]:
        user_ref = "target_users[0]"
        first_outcome = "desired_outcomes[0]"
        second_outcome = (
            "desired_outcomes[1]"
            if len(source.desired_outcomes) > 1
            else first_outcome
        )
        stories = [
            UserStory(
                id="US-001",
                title="Browse the product catalog",
                as_a=MockProvider._actor_phrase(source.target_users[0]),
                i_want="to browse products in the catalog",
                so_that="I can find products to order",
                acceptance_criteria=[
                    AcceptanceCriterion(
                        id="AC-001",
                        given="the fictional product catalog contains products",
                        when="the shopper opens the catalog",
                        then="the shopper can view products in the catalog",
                        source_refs=["business_brief", user_ref, first_outcome],
                        confidence=Confidence.HIGH,
                    )
                ],
                source_refs=["business_brief", user_ref, first_outcome],
                confidence=Confidence.HIGH,
            )
        ]

        if "cart" in source.business_brief.lower():
            stories.append(
                UserStory(
                    id="US-002",
                    title="Add products to a cart",
                    as_a=MockProvider._actor_phrase(source.target_users[0]),
                    i_want="to add products to a cart",
                    so_that="I can prepare an order",
                    acceptance_criteria=[
                        AcceptanceCriterion(
                            id="AC-002",
                            given="a shopper has chosen a product",
                            when="the shopper adds it to the cart",
                            then="the product is included in the cart",
                            source_refs=["business_brief", user_ref, first_outcome],
                            confidence=Confidence.HIGH,
                        )
                    ],
                    source_refs=["business_brief", user_ref, first_outcome],
                    confidence=Confidence.HIGH,
                )
            )

        text = source.business_brief.lower()
        if "status" in text or "track" in text:
            stories.append(
                UserStory(
                    id=f"US-{len(stories) + 1:03d}",
                    title="View order status",
                    as_a=MockProvider._actor_phrase(source.target_users[0]),
                    i_want="to view the status of an order after submission",
                    so_that="I can check the progress of my fictional order",
                    acceptance_criteria=[
                        AcceptanceCriterion(
                            id=f"AC-{len(stories) + 1:03d}",
                            given="a shopper has submitted an order",
                            when="the shopper opens the order status view",
                            then="the order status is displayed",
                            source_refs=["business_brief", user_ref, second_outcome],
                            confidence=Confidence.HIGH,
                        )
                    ],
                    source_refs=["business_brief", user_ref, second_outcome],
                    confidence=Confidence.HIGH,
                )
            )
        if "place order" in text or "place orders" in text or "submit an order" in text:
            stories.append(
                UserStory(
                    id=f"US-{len(stories) + 1:03d}",
                    title="Submit an order",
                    as_a=MockProvider._actor_phrase(source.target_users[0]),
                    i_want="to place an order from the cart",
                    so_that="I can submit the products I selected",
                    acceptance_criteria=[
                        AcceptanceCriterion(
                            id=f"AC-{len(stories) + 1:03d}",
                            given="a shopper has products in the cart",
                            when="the shopper places an order",
                            then="the order is submitted",
                            source_refs=["business_brief", user_ref, first_outcome],
                            confidence=Confidence.HIGH,
                        )
                    ],
                    source_refs=["business_brief", user_ref, first_outcome],
                    confidence=Confidence.HIGH,
                )
            )
        return stories

    @staticmethod
    def _library_stories(source: SourceInput) -> list[UserStory]:
        user_ref = "target_users[0]"
        outcome_ref = "desired_outcomes[0]"
        return [
            UserStory(
                id="US-001",
                title="Reserve library books",
                as_a=MockProvider._actor_phrase(source.target_users[0]),
                i_want="to reserve books",
                so_that="I can reserve up to three books",
                acceptance_criteria=[
                    AcceptanceCriterion(
                        id="AC-001",
                        given="a library member is reserving books",
                        when="the member attempts to reserve a book",
                        then="the member can have no more than three reserved books",
                        source_refs=["business_brief", user_ref, outcome_ref],
                        confidence=Confidence.HIGH,
                    )
                ],
                source_refs=["business_brief", user_ref, outcome_ref],
                confidence=Confidence.HIGH,
            )
        ]

    @staticmethod
    def _generic_story(source: SourceInput) -> list[UserStory]:
        role = MockProvider._actor_phrase(source.target_users[0])
        outcome_ref = "desired_outcomes[0]"
        return [
            UserStory(
                id="US-001",
                title=f"Use the stated {source.domain} capability",
                as_a=role,
                i_want="to use the capability described in the business brief",
                so_that=source.desired_outcomes[0],
                acceptance_criteria=[
                    AcceptanceCriterion(
                        id="AC-001",
                        given="the fictional application is available",
                        when=f"the {role} uses the capability described in the business brief",
                        then="the outcome described in the business brief is available",
                        source_refs=["business_brief", "target_users[0]", outcome_ref],
                        confidence=Confidence.MEDIUM,
                    )
                ],
                source_refs=["business_brief", "target_users[0]", outcome_ref],
                confidence=Confidence.MEDIUM,
            )
        ]

    def generate(self, source: SourceInput) -> str:
        text = f"{source.domain} {source.business_brief}".lower()
        if "gym" in text or "membership" in text:
            stories = self._gym_stories(source)
        elif "library" in text or "reserve" in text or "book" in text:
            stories = self._library_stories(source)
        elif "e-commerce" in text or "ecommerce" in text or "cart" in text:
            stories = self._ecommerce_stories(source)
        else:
            stories = self._generic_story(source)

        response = GenerationResponse(
            schema_version="1.0",
            status="success",
            generation=self._metadata(),
            stories=stories,
            open_questions=[],
            assumptions=[],
            uncertainties=[],
            warnings=[],
            errors=[],
        )
        return json.dumps(response.model_dump(mode="json"), ensure_ascii=False)
