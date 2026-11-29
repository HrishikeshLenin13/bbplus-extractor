# Maintenance quality batch 01

Fifteen offline, synthetic improvements validated by `test_maintenance_quality_batch_01.py`:

1. Strip LearnDash choice status labels from choice text.
2. Extract `passage_text` from `.lsqb-passage-content`.
3. Extract `passage_html` from `.lsqb-passage-content`.
4. Keep question stems separate from embedded passage text.
5. Honor lazy-loaded media via `data-lazy-src`.
6. Percent-decode normalized URL paths.
7. Collapse duplicate slashes in normalized paths.
8. Reject blank URL strings in `normalize`.
9. Ignore `javascript:` anchors during link discovery.
10. Treat `data-is-correct="1"` as an explicit correct marker.
11. Strip inline `on*` event handlers from cleaned HTML.
12. Reject non-object JSONL choice entries.
13. Reject non-list `correct_option_indexes` values.
14. Accept `www.bbplus.plus` hostnames.
15. Resolve relative quiz links against the page URL.

All checks are local; no live extraction or content download is performed.