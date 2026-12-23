# Running CineMind AI

Use Python 3.11. From the source root install requirements-lock.txt in an isolated environment, then run `python -m src.audit` and `python prepare_release.py`. Keep config, reports, data/processed and artifacts/final together. Only the initial dataset download and package install require network access. The release refit uses the historical Windows CSV line endings on every platform. Run `python run_app.py --check` with ports free and `python run_app.py`. Ctrl+C stops both processes.

No environment variables are required. Leave LLM_PROVIDER=rule_based. For an authorized provider supply the model and backend credentials at runtime using a secret manager. Never put keys in images or browser settings. Keep CORS_ORIGINS empty for server-side calls.

## Containers

Prepare the same files on the host, stop native servers, run `docker compose config --quiet`, then `docker compose up --build`. The non-root frontend calls http://backend:8000. Read-only mounts supply model files, processed data and reports. Check http://localhost:8000/health for ready and http://localhost:8501/_stcore/health for ok. Inspect service logs for readiness problems. Run `docker compose down` for shutdown. Docker was unavailable during preparation. Runtime behavior still needs a Docker host.

## Troubleshooting and optional hosting

For mismatches restore the original snapshot, frozen JSON and exact versions. Rebuild in a fresh folder. Never clear evaluation safeguards to solve startup issues. For occupied ports stop your own instance or adjust API_PORT, BACKEND_URL and STREAMLIT_SERVER_PORT together.

For a private cloud trial provision two services on an internal network, encrypted storage and read-only bundles. Restrict ingress to an authenticated TLS proxy with WebSocket support. Apply quotas there and optionally set REQUESTS_PER_MINUTE on the API. Use one worker. Session memory expires after 60 idle minutes by default and is lost on restart. Before scaling out, implement shared revision-checked storage, account isolation and retention controls. Confirm data usage rights before hosting.
