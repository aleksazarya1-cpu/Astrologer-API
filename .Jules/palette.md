# Palette's Journal - Critical UX & Accessibility Learnings

## 2026-08-10 - Fuzzy Field Error Suggestion Pattern
**Learning:** A REST API's primary user interface is its error messages. When strict schema validation is enforced, rejecting misspelled or unexpected input fields without guidance causes high friction. By integrating case-insensitive normalization and fuzzy-matching suggestions (e.g. via `difflib.get_close_matches`), we provide actionable guidance that instantly corrects developer mistakes.
**Action:** Use standard fuzzy matching tools (like `difflib`) in FastAPI exception handlers to suggest corrections from a predefined list of valid schema fields when validation errors (`extra_forbidden`) are raised.
