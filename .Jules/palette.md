# Palette's Journal - Critical UX & Accessibility Learnings

## 2026-08-12 - Fuzzy matching for unrecognized request parameters
**Learning:** When API consumers provide extra/unknown fields in request payloads, generic rejection errors ("extra_forbidden") cause frustration and lead to a trial-and-error approach. Enriched validation messages with both explicit mappings (e.g. country -> nation) and dynamic fuzzy matching (e.g. latide -> latitude) provide immediate clarity and improve developer-facing micro-UX significantly.
**Action:** Use `difflib.get_close_matches` alongside an explicit mapping dictionary (`FIELD_CORRECTIONS`) of expected/valid API fields to suggest the closest matches dynamically in validation handlers.
