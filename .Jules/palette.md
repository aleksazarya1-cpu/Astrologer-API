# Palette's UX Journal - Astrologer API

## 2026-09-02 - Fuzzy Field Validation DX
**Learning:** For REST APIs, developer experience (DX) is the core user experience. When users pass misspelled parameters or invalid extra fields, providing fuzzy-matched suggestions (excluding self-references) drastically improves error recoverability.
**Action:** When validating request payloads, offer closest match suggestions using `difflib.get_close_matches` against predefined valid field schemas.
