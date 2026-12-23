# HTTP conversation checks

- mode = rule_based
- total = 20
- passed = 20
- failed = 0
- pass_percentage = 100.0
- hard_filter_violations = 0
- invalid_movie_ids = 0
- invented_titles = 0
- unsupported_claims = 0
- cross_session_leaks = 0
- manual_review = 0
- duplicates = 0
- turns = 34
- average_ms = 7.614
- p95_ms = 10.62

## Failures

No scripted failures.

Checks cover catalog identity, filters, counts, source genres, explanation templates and an independent sentinel session. See the JSON for expected and actual state on every scripted turn. Timings include HTTP after startup. Provider labels indicate the actual parser for each turn. Scripted success does not measure subjective movie quality.

MovieLens contains no real conversations. Offline instruction following only. Mock providers are unit tested separately. No live LLM calls or satisfaction measurements.