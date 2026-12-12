from __future__ import annotations

import json
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def test_cases() -> dict:
    path = Path(__file__).resolve().parents[1] / "examples" / "test_cases.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def valid_input(test_cases: dict) -> dict:
    return next(case["input"] for case in test_cases["cases"] if case["id"] == "AT-001")
