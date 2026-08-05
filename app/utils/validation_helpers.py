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


_LAZY_FIELDS: dict[str, list[str]] = {}


def _get_valid_fields(parent_key: str | None) -> list[str]:
    """Retrieve the list of valid fields for a given parent key context."""
    if not _LAZY_FIELDS:
        try:
            from app.types.request_models import (
                SubjectModel,
                ReturnLocationModel,
                BirthChartRequestModel,
                BirthChartDataRequestModel,
                SynastryChartRequestModel,
                SynastryChartDataRequestModel,
                TransitChartRequestModel,
                TransitChartDataRequestModel,
                NowChartRequestModel,
                NowSubjectRequestModel,
                BirthDataRequestModel,
                CompositeChartRequestModel,
                CompositeChartDataRequestModel,
                PlanetaryReturnRequestModel,
                PlanetaryReturnDataRequestModel,
                MoonPhaseRequestModel,
                NowMoonPhaseRequestModel,
            )

            # 1. Subject context fields
            _LAZY_FIELDS["subject"] = list(SubjectModel.model_fields.keys())

            # 2. Location context fields
            _LAZY_FIELDS["location"] = list(ReturnLocationModel.model_fields.keys())

            # 3. Root context fields (union of all fields from all top-level request models)
            root_models = [
                BirthChartRequestModel,
                BirthChartDataRequestModel,
                SynastryChartRequestModel,
                SynastryChartDataRequestModel,
                TransitChartRequestModel,
                TransitChartDataRequestModel,
                NowChartRequestModel,
                NowSubjectRequestModel,
                BirthDataRequestModel,
                CompositeChartRequestModel,
                CompositeChartDataRequestModel,
                PlanetaryReturnRequestModel,
                PlanetaryReturnDataRequestModel,
                MoonPhaseRequestModel,
                NowMoonPhaseRequestModel,
            ]

            root_fields = set()
            for model in root_models:
                root_fields.update(model.model_fields.keys())

            _LAZY_FIELDS["root"] = list(root_fields)

        except Exception:
            # Fallback to hardcoded lists if import fails for any reason
            _LAZY_FIELDS["subject"] = [
                "year", "month", "day", "hour", "minute", "second", "longitude", "latitude", "altitude",
                "city", "nation", "timezone", "is_dst", "geonames_username", "name", "zodiac_type",
                "sidereal_mode", "perspective_type", "houses_system_identifier", "custom_ayanamsa_t0",
                "custom_ayanamsa_ayan_t0"
            ]
            _LAZY_FIELDS["location"] = [
                "city", "nation", "longitude", "latitude", "timezone", "altitude", "geonames_username"
            ]
            _LAZY_FIELDS["root"] = [
                "active_points", "active_aspects", "distribution_method", "custom_distribution_weights",
                "theme", "language", "split_chart", "transparent_background", "show_house_position_comparison",
                "show_cusp_position_comparison", "show_degree_indicators", "show_aspect_icons", "custom_title",
                "style", "show_zodiac_background_ring", "double_chart_aspect_grid_type", "subject",
                "first_subject", "second_subject", "include_house_comparison", "include_relationship_score",
                "transit_subject", "name", "zodiac_type", "sidereal_mode", "perspective_type",
                "houses_system_identifier", "year", "month", "day", "iso_datetime", "wheel_type",
                "return_location", "hour", "minute", "second", "latitude", "longitude", "timezone",
                "using_default_location", "location_precision"
            ]

    if parent_key in ("subject", "first_subject", "second_subject", "transit_subject"):
        return _LAZY_FIELDS["subject"]
    elif parent_key == "return_location":
        return _LAZY_FIELDS["location"]
    else:
        return _LAZY_FIELDS["root"]


def get_field_correction(field_name: str, parent_key: str | None = None) -> str | None:
    """
    Get the correction suggestion for an incorrect field name.

    Args:
        field_name: The incorrect field name from the request.
        parent_key: The parent key context (e.g. 'subject', 'return_location').

    Returns:
        A correction message if a known correction exists or a close match is found.
    """
    normalized = field_name.lower().strip()

    # Priority 1: Explicit hardcoded mappings
    if normalized in FIELD_CORRECTIONS:
        return FIELD_CORRECTIONS[normalized]

    # Priority 2: Fuzzy matching using difflib
    valid_fields = _get_valid_fields(parent_key)
    close_matches = difflib.get_close_matches(normalized, valid_fields, n=1, cutoff=0.6)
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
    loc_strs = [str(loc) for loc in location]
    parent_key = None
    if len(loc_strs) >= 2:
        # The last element is the field name itself, so second-to-last is parent
        parent_key = loc_strs[-2]

    correction = get_field_correction(field_name, parent_key)
    location_str = ".".join(str(loc) for loc in location if loc != "body")

    if correction:
        return f"Extra field '{field_name}' is not allowed in '{location_str}'. Did you mean '{correction}'?"
    return f"Extra field '{field_name}' is not allowed in '{location_str}'."
