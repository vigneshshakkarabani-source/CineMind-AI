# Conversational architecture

```mermaid
flowchart TD
    U[CLI or Python client] --> M[ConversationManager]
    M --> S[Read private session snapshot]
    S --> R[Local intent rules]
    R -->|Unresolved and enabled| L[OpenAI or loopback Ollama]
    L --> V[Strict parsed intent]
    L -->|Timeout or invalid| Q[Clarify without applying updates]
    R -->|Supported| V
    V --> T[Catalog titles and prior display positions]
    T -->|Ambiguous| P[Store pending request and choices]
    T --> D[Propose preferences and feedback]
    T -->|WHY| E[Stored evidence]
    D -->|Conflict or unsupported| Q
    D --> F[Filter full catalog]
    F --> A[Frozen Phase 3 scorers]
    A --> B[Normalized scores minus dislike penalty]
    B --> X[Top K and grounded evidence]
    E --> H[Response]
    X --> H
    H --> C[Atomic revision-checked commit]
    C --> U
    Q --> U
    P --> U
```

The language provider has no ranking or state-writing interface. The in-memory store holds only bounded history, current preferences, pending choices, display information and session diagnostics. No production transcript is written to disk.
