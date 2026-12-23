"""Offline conversation verification and scripted evaluation."""
import argparse
import logging
from src.conversation.conversation_manager import ConversationManager
from src.evaluation.evaluate_conversations import evaluate,run_demo
from src.utils.logging_utils import configure


def main():
    configure()
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    for flag in ("verify","demo","evaluate"):
        mode.add_argument("--"+flag,action="store_true")
    parser.add_argument("--provider",choices=["rule_based"],default="rule_based")
    args = parser.parse_args()
    m = ConversationManager(provider=args.provider)
    e = m.engine
    if len(e.pop.index)!=9742 or e.selection["model"] not in e.models:
        raise ValueError("Check the Phase 3 catalog and saved selection")
    for name,rows in e.compare_models(1).items():
        ids = {r["movieId"] for r in rows}
        if len(ids)!=10 or not ids.issubset(e.pop.index) or ids&e.pop.seen[1]:
            raise ValueError("Invalid saved recommendations for "+name)
    s = m.start_session()
    result = m.chat(s,"Recommend action movies after 2010")
    if not result.recommendations or any(r.year<=2010 or "Action" not in r.genres for r in result.recommendations):
        raise ValueError("Offline filter verification failed")
    m.end_session(s)
    logging.info("Verified four models, 9742 movies and offline conversation filters")
    if args.verify:
        return
    if not args.evaluate:
        run_demo(m)
    if not args.demo:
        summary = evaluate(m)
        if summary["passed"]<18 or any(summary[k] for k in ("hard_filter_violations",
                "invalid_movie_ids","invented_titles","unsupported_claims","cross_session_leaks","manual_review")):
            raise SystemExit("Review reports/conversation/failure_cases.md")


if __name__=="__main__":
    main()
