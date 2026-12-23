# Conversation checks

- mode = offline rule_based
- total = 20
- passed = 20
- failed = 0
- hard_filter_violations = 0
- invalid_movie_ids = 0
- invented_titles = 0
- unsupported_claims = 0
- cross_session_leaks = 0
- manual_review = 0
- duplicates = 0
- turns = 34
- average_ms = 1.272
- p95_ms = 2.118

Latency covers complete turns after initialization. Checks compare item IDs, titles, filters, source genres, positive counts and exact explanation templates against the local catalog. Unrecognized phrasing needs manual review. Qualitative relevance and tone require human review. Provider names per turn distinguish rule routing from remote calls. Mock tests are separate.