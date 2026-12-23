# CineMind AI application architecture

```mermaid
flowchart TD
  U[Viewer browser] --> S[Streamlit on loopback]
  S --> C[Typed HTTP client]
  C --> F[FastAPI single worker]
  F --> V[Validated requests and safe errors]
  V --> T[Private turn snapshot]
  T <--> M[Session manager]
  T --> D[Conversation manager]
  D --> L[Local rules or optional LLM provider]
  L --> P[Validated preferences and references]
  P --> R[Recommendation engine and filters]
  R --> ML[Saved popularity, factor, genre and fusion models]
  R --> DB[MovieLens catalog and training summaries]
  ML --> E[Reranking and evidence]
  DB --> E
  E --> M
  M --> F
  F --> C
  V --> A[Aggregate audit and validation reports]
```

The client keeps a session ID in Streamlit memory. Catalog data is shared within the API worker.
Profile changes create distinct sessions. Deadline and revision checks run before a staged turn commits.
Requests never transmit provider credentials to the viewer. The API is intended for local use only.
