# Clean reconstruction

Created a separate seeded CPython 3.11.15 environment with uv and installed requirements-lock.txt. pip check passed. The initial extraction revealed that standalone conversation tests still depended on the original Phase 3 joblib files. The loader now recognizes an installation containing only final refits.

The next run extracted 01_Source_Code into a temporary folder. The only supplied data was the original cached GroupLens ZIP. The audit extracted the tables, the portable exporter reproduced the frozen training, validation and catalog fingerprints, and training rebuilt four models at the frozen settings. The verifier used saved predictions. All 115 tests passed with one upstream deprecation warning. FastAPI and Streamlit started on isolated ports. A two-turn session retained Shutter Island after a genre exclusion. Seen feedback removed the selected title.

Reproduce after packaging with python check_rebuild.py from a prepared workspace. The automated check uses the invoking Python interpreter. Run it in a separate locked environment for isolation. Docker and live providers remain unverified.
