"""
Validation helpers for input validation and error message enrichment.

This module provides utilities to generate helpful error messages when users
send incorrect field names in their requests.
"""

from __future__ import annotations

import difflib
from typing import Any

# Mapping of common incorrect field names to their correct alternatives
FIELD_CORRECTIONS: dict[str, str] = {
    "country": "nation",
    "state": "city (include state in city field, e.g. 'Amherst, Massachusetts')",
    "house_system": "houses_system_identifier",
    "lat": "latitude",
    "lng": "longitude",
    "lon": "longitude",
    "tz": "timezone",
    "name_first": "name",
    "first_name": "name",
    "last_name": "name",
    "birth_year": "year",
    "birth_month": "month",
    "birth_day": "day",
    "birth_hour": "hour",
    "birth_minute": "minute",
    "dob": "year, month, day (use separate fields)",
    "date_of_birth": "year, month, day (use separate fields)",
    "time_of_birth": "hour, minute (use separate fields)",
    "location": "latitude, longitude, timezone (use separate fields)",
    "coordinates": "latitude, longitude (use separate fields)",
    "zodiac": "zodiac_type",
    "sidereal": "sidereal_mode",
    "ayanamsha": "sidereal_mode",
    "perspective": "perspective_type",
    "house_sys": "houses_system_identifier",
    "houses": "houses_system_identifier",
}


def get_field_correction(field_name: str) -> str | None:
    """
    Get the correction suggestion for an incorrect field name.

    Args:
        field_name: The incorrect field name from the request.

    Returns:
        A correction message if a known correction exists, None otherwise.
    """
    normalized = field_name.lower().strip()
    return FIELD_CORRECTIONS.get(normalized)


def get_candidate_fields(location: list[Any]) -> set[str]:
    """
    Dynamically extract valid fields from Pydantic models in app/types/request_models.py
    based on the error location.
    """
    try:
        from app.types import request_models
        from pydantic import BaseModel
    except ImportError:
        return set()

    # Identify parent if there's one
    parent = None
    if len(location) >= 2:
        parent = str(location[-2]).lower()

    if parent in ("subject", "first_subject", "second_subject"):
        model_class = getattr(request_models, "SubjectModel", None)
        if model_class and issubclass(model_class, BaseModel):
            return set(model_class.model_fields.keys())
    elif parent == "transit_subject":
        model_class = getattr(request_models, "TransitSubjectModel", None)
        if model_class and issubclass(model_class, BaseModel):
            return set(model_class.model_fields.keys())
    elif parent == "return_location":
        model_class = getattr(request_models, "ReturnLocationModel", None)
        if model_class and issubclass(model_class, BaseModel):
            return set(model_class.model_fields.keys())

    # Fallback / root: collect all valid fields across all BaseModel classes in request_models
    all_fields = set()
    import inspect
    for _, obj in inspect.getmembers(request_models, inspect.isclass):
        if issubclass(obj, BaseModel) and obj is not BaseModel:
            all_fields.update(obj.model_fields.keys())
    return all_fields


def format_extra_field_error(field_name: str, location: list[Any]) -> str:
    """
    Format an error message for an extra field, including correction if available.

    Args:
        field_name: The extra field name that was sent.
        location: The path location of the field in the request body.

    Returns:
        A formatted error message with optional correction suggestion.
    """
    correction = get_field_correction(field_name)
    location_str = ".".join(str(loc) for loc in location if loc != "body")

    if correction:
        return f"Extra field '{field_name}' is not allowed in '{location_str}'. Did you mean '{correction}'?"

    # Fallback to dynamic fuzzy matching using difflib
    candidates = get_candidate_fields(location)
    normalized_candidates = {c.lower(): c for c in candidates}
    normalized_field = field_name.lower().strip()

    matches = difflib.get_close_matches(normalized_field, list(normalized_candidates.keys()), n=1, cutoff=0.6)
    if matches:
        suggestion = normalized_candidates[matches[0]]
        if suggestion.lower() != normalized_field:
            return f"Extra field '{field_name}' is not allowed in '{location_str}'. Did you mean '{suggestion}'?"

    return f"Extra field '{field_name}' is not allowed in '{location_str}'."
