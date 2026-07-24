# Palette's Journal - Astrologer API

## 2026-07-24 - API Validation Suggestions as a Micro-UX Pattern
**Learning:** For backend APIs or CLI interfaces with strict validation (e.g., throwing 422 Unprocessable Entity for invalid parameters), standard error messages are often frustrating and inaccessible. Providing a multi-layered suggestions helper (first checking case-insensitive exact matches, then fuzzy matching, and finally substring searches) for complex and standardized inputs like IANA timezones and request fields elevates the developer experience, making integrations seamless.
**Action:** Next time an API has strict validation on a set of standardized inputs or request models, design validation errors to suggest corrections dynamically rather than simply reporting failure.
