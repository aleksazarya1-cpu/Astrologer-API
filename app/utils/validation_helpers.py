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


def get_all_valid_fields() -> list[str]:
    """Dynamically extract all valid field names from Pydantic request models."""
    try:
        import inspect
        from pydantic import BaseModel
        from app.types import request_models

        fields = set()
        for _, obj in inspect.getmembers(request_models, inspect.isclass):
            if issubclass(obj, BaseModel) and obj is not BaseModel:
                fields.update(obj.model_fields.keys())
        return sorted(list(fields))
    except Exception:
        # Fallback to a static list if anything fails
        return [
            "year", "month", "day", "hour", "minute", "second", "longitude", "latitude",
            "altitude", "city", "nation", "timezone", "is_dst", "geonames_username", "name",
            "zodiac_type", "sidereal_mode", "perspective_type", "houses_system_identifier",
            "custom_ayanamsa_t0", "custom_ayanamsa_ayan_t0", "subject", "first_subject",
            "second_subject", "transit_subject", "return_location", "active_points",
            "active_aspects", "distribution_method", "custom_distribution_weights", "theme",
            "language", "split_chart", "transparent_background", "show_house_position_comparison",
            "show_cusp_position_comparison", "show_degree_indicators", "show_aspect_icons",
            "custom_title", "style", "show_zodiac_background_ring", "double_chart_aspect_grid_type",
            "include_house_comparison", "include_relationship_score", "iso_datetime", "wheel_type",
            "using_default_location", "location_precision"
        ]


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

    # Fallback to fuzzy matching if no explicit correction exists
    if not correction:
        normalized = field_name.lower().strip()
        all_valid = get_all_valid_fields()
        matches = difflib.get_close_matches(normalized, all_valid, n=1, cutoff=0.6)
        if matches:
            correction = matches[0]

    location_str = ".".join(str(loc) for loc in location if loc != "body")

    if correction:
        return f"Extra field '{field_name}' is not allowed in '{location_str}'. Did you mean '{correction}'?"
    return f"Extra field '{field_name}' is not allowed in '{location_str}'."
