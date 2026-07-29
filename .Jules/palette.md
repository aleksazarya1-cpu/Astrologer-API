## 2026-07-29 - Fuzzy Matching for Developer-UX
**Learning:** For API endpoints, strict schema validation (e.g., Pydantic extra="forbid") can cause user frustration unless accompanied by clear, actionable correction suggestions for minor typos.
**Action:** Use Python's built-in `difflib.get_close_matches` with a cutoff parameter (e.g., `0.7`) to dynamically map misspelled fields to their nearest valid counterparts, enhancing developer-UX without manual hardcoded listings.
