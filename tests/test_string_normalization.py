"""
Tests for case-insensitive and abbreviation normalization of request model parameters.

Verifies that lowercase and abbreviated values for:
- zodiac_type (e.g. "tropic", "tropical", "sidereal")
- sidereal_mode (e.g. "lahiri", "fagan_bradley")
- perspective_type (e.g. "apparent geocentric", "heliocentric")
- houses_system_identifier (e.g. "p", "k", "i", "I")
are correctly parsed and normalized to their canonical forms.
"""

from __future__ import annotations

from fastapi.testclient import TestClient
from app.types.request_models import SubjectModel, NowSubjectDefinitionModel


def test_subject_model_zodiac_normalization() -> None:
    """Verify zodiac_type is normalized correctly."""
    # Test lowercase and abbreviation "tropic"
    m1 = SubjectModel(
        name="Test",
        year=1990, month=6, day=15, hour=12, minute=0,
        city="London", nation="GB", timezone="Europe/London",
        latitude=51.5, longitude=-0.1,
        zodiac_type="tropic"  # type: ignore
    )
    assert m1.zodiac_type == "Tropical"

    m2 = SubjectModel(
        name="Test",
        year=1990, month=6, day=15, hour=12, minute=0,
        city="London", nation="GB", timezone="Europe/London",
        latitude=51.5, longitude=-0.1,
        zodiac_type="tropical "  # type: ignore
    )
    assert m2.zodiac_type == "Tropical"

    # Test sidereal
    m3 = SubjectModel(
        name="Test",
        year=1990, month=6, day=15, hour=12, minute=0,
        city="London", nation="GB", timezone="Europe/London",
        latitude=51.5, longitude=-0.1,
        zodiac_type="sidereal",  # type: ignore
        sidereal_mode="lahiri"  # type: ignore
    )
    assert m3.zodiac_type == "Sidereal"
    assert m3.sidereal_mode == "LAHIRI"


def test_subject_model_perspective_and_houses_normalization() -> None:
    """Verify perspective_type and houses_system_identifier are normalized correctly."""
    m = SubjectModel(
        name="Test",
        year=1990, month=6, day=15, hour=12, minute=0,
        city="London", nation="GB", timezone="Europe/London",
        latitude=51.5, longitude=-0.1,
        perspective_type="heliocentric",  # type: ignore
        houses_system_identifier="k"  # type: ignore
    )
    assert m.perspective_type == "Heliocentric"
    assert m.houses_system_identifier == "K"


def test_subject_model_house_i_preservation() -> None:
    """Verify house systems 'i' and 'I' are preserved as-is."""
    m_lower = SubjectModel(
        name="Test",
        year=1990, month=6, day=15, hour=12, minute=0,
        city="London", nation="GB", timezone="Europe/London",
        latitude=51.5, longitude=-0.1,
        houses_system_identifier="i"  # type: ignore
    )
    assert m_lower.houses_system_identifier == "i"

    m_upper = SubjectModel(
        name="Test",
        year=1990, month=6, day=15, hour=12, minute=0,
        city="London", nation="GB", timezone="Europe/London",
        latitude=51.5, longitude=-0.1,
        houses_system_identifier="I"  # type: ignore
    )
    assert m_upper.houses_system_identifier == "I"


def test_now_subject_definition_normalization() -> None:
    """Verify NowSubjectDefinitionModel normalizes correctly."""
    m = NowSubjectDefinitionModel(
        zodiac_type="sidereal",  # type: ignore
        sidereal_mode="fagan_bradley",  # type: ignore
        perspective_type="apparent geocentric",  # type: ignore
        houses_system_identifier="p"  # type: ignore
    )
    assert m.zodiac_type == "Sidereal"
    assert m.sidereal_mode == "FAGAN_BRADLEY"
    assert m.perspective_type == "Apparent Geocentric"
    assert m.houses_system_identifier == "P"


def test_api_integration_normalization(client: TestClient) -> None:
    """Verify that end-to-end API request works with lowercase and shorthand values."""
    payload = {
        "subject": {
            "name": "API Integration normalization test",
            "year": 1990,
            "month": 6,
            "day": 15,
            "hour": 14,
            "minute": 30,
            "longitude": -72.52,
            "latitude": 42.37,
            "city": "Amherst",
            "nation": "US",
            "timezone": "America/New_York",
            "zodiac_type": "tropic",
            "perspective_type": "apparent geocentric",
            "houses_system_identifier": "k"
        }
    }

    response = client.post("/api/v5/subject", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "OK"
    assert body["subject"]["zodiac_type"] == "Tropical"
    assert body["subject"]["perspective_type"] == "Apparent Geocentric"
    assert body["subject"]["houses_system_identifier"] == "K"
