"""Repeatable offline web verification. Private ports and scoped child processes."""
import argparse
import os
import subprocess
import sys
from pathlib import Path
import requests
from run_app import check,servers,test_config
from frontend.services.api_client import APIClient

ROOT = Path(__file__).resolve().parent
OUT = ROOT/"reports/application"


def run(*args):
    subprocess.run([sys.executable,*args],cwd=ROOT,check=True,
                   env=dict(os.environ,LLM_PROVIDER="rule_based",PYTHONUTF8="1"))


def verify():
    run("-m","pip","check")
    run("-m","compileall","-q","src","backend","frontend")
    check(test_config())
    run("run_phase4.py","--verify")


def report():
    import json
    summary = json.loads((OUT/"conversation_results.json").read_text(encoding="utf8"))["summary"]
    perf = (OUT/"performance_report.md").read_text(encoding="utf8")
    images = sorted((OUT/"screenshots").glob("*.png"))
    paths = "\n".join(f"- [{p.stem}](application/screenshots/{p.name})" for p in images)
    test_file = OUT/"test_results.txt"
    tests = test_file.read_text(encoding="utf8") if test_file.exists() else "Run the API and integration tests."
    text = f"""# CineMind AI | Phase 5

The Streamlit client uses HTTP for all recommendations, session operations and catalog data.
One FastAPI worker owns the frozen model artifacts, search index and conversation state.
See the [application architecture](application/architecture.md).

## Features

Home, Discover, AI Movie Assistant, My Recommendations, My Favorites, Model Analytics and About
cover browsing, preference onboarding, named feedback actions and validation diagnostics.
Artwork is generated locally. The default application needs no external inference or metadata.

## Endpoints

GET /health, /session/{{session_id}}, /movies/search, /movies/{{movie_id}}, /genres, /models and /analytics.
POST /session, /recommend, /chat, /feedback and /reset. Swagger and ReDoc describe the schemas.

## Verification

{tests}

Offline HTTP conversation checks passed {summary['passed']} of {summary['total']} scenarios across {summary['turns']} turns.
Mean chat time {summary['average_ms']} ms, P95 {summary['p95_ms']} ms.
Detected filter violations {summary['hard_filter_violations']}, invented titles {summary['invented_titles']},
unsupported template claims {summary['unsupported_claims']} and session leaks {summary['cross_session_leaks']}.
[Turn-level report](application/conversation_evaluation.md).

{perf.replace("# Local","## Local")}

## Browser captures

{paths or "No browser captures available."}

## Limits and next phase

This is a loopback demo with process-local sessions, no authentication, historical catalog data and limited English rules.
Live LLMs and TMDB were not evaluated. No test performance was measured. The saved validation winner
and settings are retained for Phase 6. Review subjective relevance and external provider behavior separately.
"""
    (ROOT/"reports/phase5_summary.md").write_text(text,encoding="utf8")


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    for flag in ("verify","test-api","test-integration","evaluate-chat","generate-report"):
        group.add_argument("--"+flag,action="store_true")
    options = parser.parse_args()
    full = not any(vars(options).values())
    os.environ["LLM_PROVIDER"]="rule_based"
    OUT.mkdir(parents=True,exist_ok=True)
    if full or options.verify:
        verify()
    if full or options.test_api:
        run("-m","pytest","tests/api","-v")
    if full or options.test_integration:
        run("-m","pytest","tests/integration","tests/frontend","-v")
    if full or options.evaluate_chat:
        from src.evaluation.evaluate_application import evaluate,timings
        from src.evaluation.evaluate_application import CatalogReference
        manager = CatalogReference()
        cfg = test_config()
        with servers(cfg,frontend=full,offline=True):
            api = APIClient(cfg.api_url)
            if api.health_check()["status"]!="ready":
                raise RuntimeError("Backend failed readiness")
            for path in ["/docs","/redoc","/openapi.json"]:
                requests.get(cfg.api_url+path,timeout=10).raise_for_status()
            if full:
                requests.get(f"http://127.0.0.1:{cfg.streamlit_server_port}",timeout=10).raise_for_status()
            evaluate(api,manager)
            if full:
                timings(api)
    if full or options.generate_report:
        report()
    print("Phase 5 checks passed for", "full pipeline" if full else sys.argv[1])


if __name__=="__main__":
    main()
