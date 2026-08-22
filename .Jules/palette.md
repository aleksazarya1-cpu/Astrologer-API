# Palette's Journal - Critical Learnings Only

## 2025-08-22 - Fuzzy Field Correction for Strict API Schemas
**Learning:** When API endpoints enforce strict schema validation (`extra="forbid"`), minor typos in request parameters lead to immediate 422 errors. Providing explicit fuzzy suggestions using `difflib` significantly improves developer experience and error recovery.
**Action:** Always exclude the field name itself from candidates when performing fuzzy matching to prevent self-referential suggestions ("Did you mean 'x'?" when sending 'x').
