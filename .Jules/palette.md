# Palette's Journal - Critical Learnings Only

## 2026-08-08 - Fuzzy Matching for API Extra Field Validation (DX)
**Learning:** For pure-API/backend services, the primary user interface is the API and its validation/error messages. Providing clear, fuzzy-matched spelling suggestions using standard libraries (such as `difflib`) drastically improves Developer Experience (DX) and makes the system feel much more delightful and intuitive to use.
**Action:** Always capture common validation points and fallback to fuzzy matching with `difflib.get_close_matches` to suggest corrections when users make typo-based validation errors. Keep lists of fields concise and inline to avoid bloat.
