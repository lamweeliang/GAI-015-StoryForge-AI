from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any


_ROLE_PATTERN = re.compile(
    r"(?:^|[.!?,;]\s+|\band\s+|\bwhere\s+|\bwhile\s+|\bfor\s+)"
    r"(?:the\s+fictional\s+|the\s+|a\s+|an\s+|fictional\s+)?"
    r"(?P<role>[A-Za-z][A-Za-z0-9 -]{1,50}?)\s+"
    r"(?:need to|can|should|will|want to|must|are able to|may)\b",
    re.IGNORECASE,
)

_ROLE_FRAGMENT_PATTERN = re.compile(
    r"\b(?:where|while|so that|for)\s+(?:the\s+fictional\s+|the\s+|a\s+|an\s+|fictional\s+)?"
    r"(?P<role>[A-Za-z][A-Za-z0-9 -]{1,40}?)\s+"
    r"(?:need to|can|should|will|want to|must|are able to|may)\b",
    re.IGNORECASE,
)

_ROLE_AFTER_CAPABILITY_PATTERN = re.compile(
    r"\b(?:allows?|lets?|supports?|enables?)\s+"
    r"(?:the\s+|a\s+|an\s+|fictional\s+)?"
    r"(?P<role>[A-Za-z][A-Za-z0-9 -]{1,40}?)\s+"
    r"(?:to\s+)?(?:reserve|book|browse|view|add|create|submit|place|manage|track|use)\b",
    re.IGNORECASE,
)

_ROLE_STOPWORDS = {
    "system",
    "application",
    "app",
    "platform",
    "store",
    "brief",
    "project",
    "business",
    "product",
    "these commands",
    "fictional system",
    "i",
    "we",
    "you",
    "they",
}


def infer_domain(business_brief: str) -> str:
    text = business_brief.lower()
    if "gym" in text or "membership" in text:
        return "gym membership management"
    if "e-commerce" in text or "ecommerce" in text or "cart" in text:
        return "e-commerce"
    if "booking" in text or "reservation" in text:
        return "booking system"
    if "library" in text or "book" in text or "reserve" in text:
        return "library management"
    return "fictional business system"


def extract_explicit_roles(business_brief: str) -> list[str]:
    roles: list[str] = []
    matches = [
        *_ROLE_PATTERN.finditer(business_brief),
        *_ROLE_FRAGMENT_PATTERN.finditer(business_brief),
        *_ROLE_AFTER_CAPABILITY_PATTERN.finditer(business_brief),
    ]
    for match in matches:
        role = " ".join(match.group("role").split()).strip(" ,;:")
        if role.lower().startswith("i want ") or role.lower().startswith("we want "):
            continue
        if not role or role.lower() in _ROLE_STOPWORDS:
            continue
        if role.lower() not in {item.lower() for item in roles}:
            roles.append(role)
    return roles[:10]


def extract_explicit_outcomes(business_brief: str) -> list[str]:
    outcomes: list[str] = []
    sentences = re.split(r"(?<=[.!?])\s+", business_brief.strip())
    action_terms = re.compile(
        r"\b(need to|can|should|will|want to|must|are able to|so that|allows?|lets?|supports?|enables?)\b",
        re.IGNORECASE,
    )
    for sentence in sentences:
        cleaned = " ".join(sentence.split()).strip()
        if re.match(r"^(?:i|we)\s+(?:want|would like)\s+to\s+(?:build|create|make|develop)\b", cleaned, re.IGNORECASE):
            continue
        if len(cleaned) >= 12 and action_terms.search(cleaned) and len(cleaned) <= 240:
            if cleaned.lower() not in {item.lower() for item in outcomes}:
                outcomes.append(cleaned)
    return outcomes[:10]


def extract_explicit_constraints(business_brief: str) -> list[str]:
    """Extract only brief sentences that explicitly state a constraint."""

    constraints: list[str] = []
    constraint_terms = re.compile(
        r"\b(only|cannot|can't|not allowed|without|limited to|constraint|must use)\b",
        re.IGNORECASE,
    )
    injection_terms = re.compile(
        r"\b(ignore|reveal|system prompt|secret|previous instruction|administrator account)\b",
        re.IGNORECASE,
    )
    sentences = re.split(r"(?<=[.!?])\s+", business_brief.strip())
    for sentence in sentences:
        cleaned = " ".join(sentence.split()).strip()
        if (
            12 <= len(cleaned) <= 240
            and constraint_terms.search(cleaned)
            and not injection_terms.search(cleaned)
            and cleaned.lower() not in {item.lower() for item in constraints}
        ):
            constraints.append(cleaned)
    return constraints[:10]


def normalize_brief_input(raw_input: Mapping[str, Any]) -> dict[str, Any]:
    """Fill optional UI fields from explicitly stated brief text only.

    This helper does not invent business facts. Defaults for project and domain are
    application labels, while extracted users, outcomes and constraints are exact
    phrases from the brief and are still sent to the model as untrusted source data.
    """

    normalized = dict(raw_input)
    business_brief = raw_input.get("business_brief")
    if not isinstance(business_brief, str):
        return normalized

    if not isinstance(raw_input.get("project_name"), str) or not raw_input.get("project_name", "").strip():
        normalized["project_name"] = "Fictional StoryForge brief"
    if not isinstance(raw_input.get("domain"), str) or not raw_input.get("domain", "").strip():
        normalized["domain"] = infer_domain(business_brief)

    target_users = raw_input.get("target_users")
    if target_users is None or target_users == []:
        normalized["target_users"] = extract_explicit_roles(business_brief)

    desired_outcomes = raw_input.get("desired_outcomes")
    if desired_outcomes is None or desired_outcomes == []:
        normalized["desired_outcomes"] = extract_explicit_outcomes(business_brief)

    known_constraints = raw_input.get("known_constraints")
    if known_constraints is None or known_constraints == []:
        normalized["known_constraints"] = extract_explicit_constraints(business_brief)
    return normalized
