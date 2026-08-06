## 2026-08-06 - API Error Message Enrichment for Developer UX
**Learning:** API consumers often struggle with strict schemas where typos lead to generic validation errors (like 422 Unprocessable Entity). Enhancing raw schema rejection with both static mapping of historical incorrect field names and dynamic fuzzy matched suggestions (using difflib) drastically reduces developer friction and speeds up debugging cycles.
**Action:** Always combine hardcoded historical field alias mapping with dynamic fuzzy string matching against expected Pydantic model schemas when validating incoming payloads.
