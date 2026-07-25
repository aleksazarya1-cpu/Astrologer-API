# Palette's Journal - Astrologer API

## 2026-07-25 - Initial Setup
**Learning:** This repository has a great feature where extra request parameters are forbidden and trigger a custom 422 validation error message, detailing which correct alternative might be intended. It uses a custom helper in `app/utils/validation_helpers.py` to suggest correct parameter names.
**Action:** Enhance the validation correction list with more comprehensive UX-focused mappings for astrological parameters, providing helpful tips when a user enters something close to what they want but slightly wrong.
