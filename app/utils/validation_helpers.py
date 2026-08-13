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

# Predefined set of all valid API fields for fuzzy match suggestions
VALID_API_FIELDS: set[str] = {
    # Subject fields
    "name",
    "year",
    "month",
    "day",
    "hour",
    "minute",
    "second",
    "longitude",
    "latitude",
    "altitude",
    "city",
    "nation",
    "timezone",
    "is_dst",
    "geonames_username",
    "zodiac_type",
    "sidereal_mode",
    "perspective_type",
    "houses_system_identifier",
    "custom_ayanamsa_t0",
    "custom_ayanamsa_ayan_t0",
    # Input/Subject structure keys
    "subject",
    "first_subject",
    "second_subject",
    "transit_subject",
    # Chart parameters & configurations
    "active_points",
    "active_aspects",
    "distribution_method",
    "custom_distribution_weights",
    "include_house_comparison",
    "include_relationship_score",
    # Rendering options
    "theme",
    "language",
    "split_chart",
    "transparent_background",
    "show_house_position_comparison",
    "show_cusp_position_comparison",
    "show_degree_indicators",
    "show_aspect_icons",
    "custom_title",
    "style",
    "show_zodiac_background_ring",
    "double_chart_aspect_grid_type",
    # Moon phase & returns options
    "using_default_location",
    "location_precision",
    "return_location",
    "wheel_type",
    "iso_datetime",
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

    # 1. Check explicit mappings first
    if normalized in FIELD_CORRECTIONS:
        return FIELD_CORRECTIONS[normalized]

    # 2. Check for a fuzzy match using difflib
    # Exclude the input field name itself from candidates to avoid self-referential suggestions
    candidates = [f for f in VALID_API_FIELDS if f != normalized]
    close_matches = difflib.get_close_matches(normalized, candidates, n=1, cutoff=0.6)
    if close_matches:
        return close_matches[0]

    return None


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
    return f"Extra field '{field_name}' is not allowed in '{location_str}'."
