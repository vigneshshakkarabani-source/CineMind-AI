# CineMind AI | Phase 5

The Streamlit client uses HTTP for all recommendations, session operations and catalog data.
One FastAPI worker owns the frozen model artifacts, search index and conversation state.
See the [application architecture](application/architecture.md).

## Features

Home, Discover, AI Movie Assistant, My Recommendations, My Favorites, Model Analytics and About
cover browsing, preference onboarding, named feedback actions and validation diagnostics.
Artwork is generated locally. The default application needs no external inference or metadata.

## Endpoints

GET /health, /session/{session_id}, /movies/search, /movies/{movie_id}, /genres, /models and /analytics.
POST /session, /recommend, /chat, /feedback and /reset. Swagger and ReDoc describe the schemas.

## Verification

113 pytest tests passed including 76 prior, 30 API and seven integration and frontend tests. Chrome exercised three favorites, demo viewer switching, all five feedback actions, reset, multi-turn chat, search, navigation and nine charts. Desktop and narrow screenshots are listed below. Provider fallback tests were mocked. Live LLMs were not called.


Offline HTTP conversation checks passed 20 of 20 scenarios across 34 turns.
Mean chat time 7.33 ms, P95 9.695 ms.
Detected filter violations 0, invented titles 0,
unsupported template claims 0 and session leaks 0.
[Turn-level report](application/conversation_evaluation.md).

## Local HTTP latency

One warm-up excluded per endpoint. Sequential calls include loopback HTTP, JSON and client schema validation. Chat uses rules. Feedback repeats the same like to check idempotency. No browser rendering or external inference is included.

|Endpoint|Runs|Mean ms|Median ms|P95 ms|
|---|---:|---:|---:|---:|
|health|20|2.483|2.428|3.209|
|search|20|4.89|4.69|5.775|
|recommend|20|8.382|8.359|9.375|
|chat|20|10.218|10.151|11.382|
|feedback|20|10.094|9.986|11.291|
|reset|20|3.671|3.393|4.934|

## Browser captures

- [about](application/screenshots/about.png)
- [analytics](application/screenshots/analytics.png)
- [assistant](application/screenshots/assistant.png)
- [chat](application/screenshots/chat.png)
- [discover](application/screenshots/discover.png)
- [favorites](application/screenshots/favorites.png)
- [home](application/screenshots/home.png)
- [mobile-list](application/screenshots/mobile-list.png)
- [mobile](application/screenshots/mobile.png)
- [recommendations](application/screenshots/recommendations.png)
- [validation](application/screenshots/validation.png)

## Limits and next phase

This is a loopback demo with process-local sessions, no authentication, historical catalog data and limited English rules.
Live LLMs and TMDB were not evaluated. No test performance was measured. The saved validation winner
and settings are retained for Phase 6. Review subjective relevance and external provider behavior separately.
