"""
Validation helpers for input validation and error message enrichment.

This module provides utilities to generate helpful error messages when users
send incorrect field names in their requests.
"""

from __future__ import annotations

import difflib
from typing import Any
from pytz import all_timezones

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

# Complete set of allowed API fields across all endpoints for fuzzy matching fallback
ALLOWED_FIELDS = {
    "year", "month", "day", "hour", "minute", "second",
    "longitude", "latitude", "altitude", "city", "nation", "timezone",
    "is_dst", "geonames_username", "name", "zodiac_type", "sidereal_mode",
    "perspective_type", "houses_system_identifier", "custom_ayanamsa_t0",
    "custom_ayanamsa_ayan_t0", "theme", "language", "split_chart",
    "transparent_background", "show_house_position_comparison",
    "show_cusp_position_comparison", "show_degree_indicators",
    "show_aspect_icons", "custom_title", "style", "show_zodiac_background_ring",
    "double_chart_aspect_grid_type", "first_subject", "second_subject",
    "transit_subject", "include_house_comparison", "include_relationship_score",
    "wheel_type", "return_location", "iso_datetime", "active_points",
    "active_aspects", "distribution_method", "custom_distribution_weights"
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
    normalized_field = field_name.lower().strip()

    if not correction:
        # Fallback to fuzzy match on ALLOWED_FIELDS
        matches = difflib.get_close_matches(normalized_field, list(ALLOWED_FIELDS), n=1, cutoff=0.6)
        if matches:
            correction = matches[0]

    location_str = ".".join(str(loc) for loc in location if loc != "body")

    if correction:
        return f"Extra field '{field_name}' is not allowed in '{location_str}'. " f"Did you mean '{correction}'?"
    return f"Extra field '{field_name}' is not allowed in '{location_str}'."


def suggest_timezone(value: str) -> str | None:
    """
    Suggest a valid IANA timezone close to the invalid input value.

    Args:
        value: The invalid timezone string sent by the user.

    Returns:
        A suggestion string from the IANA timezone database, or None if no close suggestion is found.
    """
    normalized = value.strip()
    if not normalized:
        return None

    # 1. Try exact case-insensitive match (e.g. "europe/london" -> "Europe/London")
    lower_map = {tz.lower(): tz for tz in all_timezones}
    if normalized.lower() in lower_map:
        return lower_map[normalized.lower()]

    # 2. Try difflib close matches on the actual tz names
    matches = difflib.get_close_matches(normalized, list(all_timezones), n=1, cutoff=0.5)
    if matches:
        return matches[0]

    # 3. Check if any timezone contains the input word/part (case-insensitive)
    # e.g., if they input "London", we find "Europe/London"
    parts = normalized.replace(" ", "_").lower()
    for tz in all_timezones:
        if parts in tz.lower():
            return tz

    return None
