# Phase 4 | Offline conversational recommendations

The assistant combines a deterministic English parser, optional structured intent providers, an atomic session store and a filtered ranking layer over the frozen Phase 3 models. The [architecture](conversation/architecture.md) shows ownership of each operation.

## Request handling

Titles are resolved against 9,742 catalog records. Fuzzy and ambiguous matches require confirmation. One-based references use the last displayed order. The pending request retains earlier resolved names. Explicit preference operations preserve unrelated fields. Conflicts ask for clarification before a commit. Temporary history and recommendation evidence expire in memory. A reset affects only one session.

Hard year, genre and exclusion checks precede scoring. The engine supplies catalog candidates and trained scorers. A positive session profile selects genre cosine. A returning viewer without explicit preferences uses the validation winner, popularity. Skip and seen block specific titles. LIKE updates the profile. DISLIKE blocks the movie and subtracts 0.2 times maximum genre cosine to disliked titles from a normalized base score. WHY reuses the prior evidence.

## Measured behavior

- The eight-turn [demo](conversation/demo_transcript.md) starts with Shutter Island. After restricting releases to 2000 onward and excluding horror, Lantana led the list. Marking it seen promoted Swimming Pool. The assistant requested a number for the ambiguous next-film question.
- A separate anonymous dislike of the initial first title, The Shawshank Redemption, removed it. Forrest Gump fell from 0.9498 to 0.8791. The Matrix retained 0.8703 and moved from fourth to second.
- All 76 pytest cases passed, including the 30 prior tests. The full offline pipeline passed all 20 scenarios across 34 turns. Average response time was 1.272 ms and P95 was 2.118 ms on this run after initialization. Timing varies by hardware and process load.
- No hard-filter violations, invalid IDs, invented titles, unsupported template claims, duplicate lists or cross-session state changes were detected in this suite. The [evaluation report](conversation/evaluation_report.md) defines scope. No scripted failures remained. Human judgments of relevance and tone are outside these checks.
- Anonymous, user 1, explicit rule mode and both provider fallback launches processed 15 messages each plus exit with keys and models disabled.

## Limits and handoff

OpenAI and loopback Ollama support structured extraction. Verification used local rules, mocked responses and unavailable-provider fallback. No paid request, model download or live accuracy test occurred. The parser handles common phrases and can miss unusual wording. The catalog lacks runtime, language, cast, plot, awards, streaming and director data. Genre ties and exposure bias remain. Sessions are process-local and have no authentication. No model was retrained, no Phase 3 result changed and no test ratings were used for conversational ranking.

The Python manager and response schema are ready for Phase 5 integration. Before external use, review session ownership, retention, provider consent, real-provider quality and operational limits. No API, UI or deployment was started.
