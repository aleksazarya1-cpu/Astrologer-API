# Palette's UX Journal

This journal tracks critical UX and accessibility learnings discovered during micro-UX work.

## 2026-07-28 - Fuzzy Matching for Extra Fields
**Learning:** For highly structured REST APIs (like Astrologer API), strict input validation errors are a major developer friction point. Offering precise, case-insensitive, fuzzy match suggestions for unrecognized fields dramatically improves developer experience (DX/UX) and reduces time spent debugging typos or slightly misremembered field names.
**Action:** Use a combination of explicit static mappings (for semantic corrections, e.g., 'country' -> 'nation') and dynamic fuzzy matching (via difflib) against a known set of valid field names.
