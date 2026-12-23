# Local trust boundary

The FastAPI lifespan loads the bundle once per worker. Inference reads it without training. Only load locally generated joblib files. Hash checks detect changes but a malicious replacement of models and manifests is outside the trust model.

Pydantic input schemas, validation of provider intents, local title resolution and template explanations bound provider output. Raw chat logging defaults off. User chat uses plain text and card markup escapes catalog text. Error bodies omit stack traces and submitted values. No credentials are required. CORS defaults closed. POST streams are capped at 64 KiB with a request deadline. REQUESTS_PER_MINUTE enables a single-worker fixed window by client address. A reverse proxy should limit body size, headers and requests at the edge too. Streamlit users can share one backend address.

Session isolation, expiry, synthetic sentinel checks, provider faults and timeouts are covered by local checks. Demo IDs are public examples. No authentication, distributed quota, persistent session storage or independent penetration test. Keep local until TLS, identity, shared storage, secret rotation and edge controls are configured.
