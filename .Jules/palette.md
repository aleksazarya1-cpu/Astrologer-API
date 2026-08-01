# Palette's Journal - Critical UX & DX Learnings

## 2026-08-01 - Fuzzy Matching for Error Messages in API Schemas
**Learning:** Developers frequently make minor typing/spelling errors (such as `latitde` instead of `latitude` or `themee` instead of `theme`) when querying our API. While explicit mapping corrections are useful, generic fuzzy-matching against all permitted request fields via a standard distance metric provides extremely high-coverage, automatic suggestions and significantly improves developer integration experience.
**Action:** Define `ALL_VALID_FIELDS` with the complete set of valid request fields across schemas and use `difflib.get_close_matches` on unknown keys to recommend the best match automatically.
