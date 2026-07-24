"""
Tests for Palette's micro-UX improvements (fuzzy field matching and timezone suggestions).
"""

from __future__ import annotations

from copy import deepcopy
from typing import Dict

import pytest
from fastapi.testclient import TestClient

from app.utils.validation_helpers import suggest_timezone


# Valid subject template for testing
VALID_SUBJECT: Dict[str, object] = {
    "name": "Palette UX Test",
    "year": 1990,
    "month": 6,
    "day": 15,
    "hour": 14,
    "minute": 30,
    "longitude": -72.5198761,
    "latitude": 42.3731948,
    "city": "Amherst, Massachusetts",
    "nation": "US",
    "timezone": "America/New_York",
}


def test_suggest_timezone() -> None:
    """Verify that suggest_timezone returns correct/helpful matches."""
    # Exact case-insensitive match
    assert suggest_timezone("europe/rome") == "Europe/Rome"
    assert suggest_timezone("EUROPE/LONDON") == "Europe/London"

    # Fuzzy match with small typo
    assert suggest_timezone("Europe/Londonn") == "Europe/London"
    assert suggest_timezone("America/NewYork") == "America/New_York"

    # Substring search (e.g., city only)
    assert suggest_timezone("London") == "Europe/London"
    assert suggest_timezone("Rome") == "Europe/Rome"
    assert suggest_timezone("New York") == "America/New_York"


def test_fuzzy_field_suggestion(client: TestClient) -> None:
    """Verify that sending a typoed field name triggers a fuzzy suggestion."""
    subject_with_typo = deepcopy(VALID_SUBJECT)
    # longitude with typo
    subject_with_typo["longtitude"] = -72.52
    payload = {"subject": subject_with_typo}

    response = client.post("/api/v5/subject", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["status"] == "ERROR"

    error_messages = [str(error.get("msg", "")) for error in body.get("errors", [])]
    assert any("longitude" in msg for msg in error_messages), f"Expected 'longitude' suggestion in {error_messages}"


def test_invalid_timezone_suggestion_subject(client: TestClient) -> None:
    """Verify that sending an invalid timezone in subject returns suggestions."""
    subject_with_bad_tz = deepcopy(VALID_SUBJECT)
    subject_with_bad_tz["timezone"] = "Europe/Londonn"
    payload = {"subject": subject_with_bad_tz}

    response = client.post("/api/v5/subject", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["status"] == "ERROR"

    error_messages = [str(error.get("msg", "")) for error in body.get("errors", [])]
    assert any("Europe/London" in msg for msg in error_messages), f"Expected suggestion in {error_messages}"


def test_invalid_timezone_suggestion_moon_phase(client: TestClient) -> None:
    """Verify that moon-phase endpoints also return timezone suggestions."""
    payload = {
        "year": 1993,
        "month": 10,
        "day": 10,
        "hour": 12,
        "minute": 12,
        "latitude": 51.5074,
        "longitude": -0.1276,
        "timezone": "Europe/Londonn",
    }

    response = client.post("/api/v5/moon-phase", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["status"] == "ERROR"

    error_messages = [str(error.get("msg", "")) for error in body.get("errors", [])]
    assert any("Europe/London" in msg for msg in error_messages), f"Expected suggestion in {error_messages}"
