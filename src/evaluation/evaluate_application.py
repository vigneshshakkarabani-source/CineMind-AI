"""Offline scenarios and localhost HTTP timings. Only synthetic prompts are saved."""
from collections import Counter
from time import perf_counter
import numpy as np
import pandas as pd
import requests
from src.conversation.schemas import ConversationState,RecommendationResponse
from src.evaluation.evaluate_conversations import violations
from src.utils.model_utils import ROOT,REPORT,read,write
from frontend.services.api_client import APIClient

OUT = REPORT/"application"


class CatalogReference:
    """Independent training/catalog reference without loading a second model bundle."""
    def __init__(self):
        from types import SimpleNamespace
        from collections import defaultdict
        import csv
        data = ROOT/"data/processed"
        def rows(name):
            with (data/name).open(encoding="utf-8-sig",newline="") as file:
                yield from csv.DictReader(file)
        self.movies = {}
        years = {}
        seen = defaultdict(set)
        for m in rows("movies_processed.csv"):
            i = int(m["movieId"])
            years[i] = int(float(m["release_year"])) if m["release_year"] else None
            self.movies[i] = dict(title=m["title"],positive_count=0,
                genres=sorted(set(m["genres"].split("|"))-{"","(no genres listed)"}))
        from itertools import chain
        extra = rows("validation.csv") if (ROOT/"artifacts/final/model_manifest.json").exists() else ()
        for r in chain(rows("train.csv"),extra):
            i = int(r["movieId"])
            seen[int(r["userId"])].add(i)
            if float(r["rating"])>=4:
                self.movies[i]["positive_count"]+=1
        self.engine = SimpleNamespace(pop=SimpleNamespace(seen=seen),get_movie_details=self.movies.get)
        self.titles = SimpleNamespace(years=years)


def timings(api,repeat=20):
    sid = api.create_session()["session_id"]
    actions = {"health":api.health_check,"search":lambda:api.search_movies("matrix"),
        "recommend":lambda:api.get_recommendations(sid),
        "chat":lambda:api.send_chat_message(sid,"I liked Shutter Island"),
        "feedback":lambda:api.submit_feedback(sid,1,"like"),"reset":lambda:api.reset_session(sid)}
    rows = []
    for name,fn in actions.items():
        times = []
        for _ in range(repeat+1):
            start = perf_counter()
            fn()
            times.append((perf_counter()-start)*1000)
        times = times[1:]
        rows.append(dict(endpoint=name,runs=repeat,average_ms=np.mean(times),
                         median_ms=np.median(times),p95_ms=np.percentile(times,95)))
    df = pd.DataFrame(rows).round(3)
    df.to_csv(OUT/"latency_results.csv",index=False)
    report = ("# Local HTTP latency\n\nOne warm-up excluded per endpoint. Sequential calls include "
        "loopback HTTP, JSON and client schema validation. Chat uses rules. Feedback repeats the same "
        "like to check idempotency. No browser rendering or external inference is included.\n\n"
        "|Endpoint|Runs|Mean ms|Median ms|P95 ms|\n|---|---:|---:|---:|---:|\n")
    report += "\n".join("|"+"|".join(map(str,r))+"|" for r in df.itertuples(index=False,name=None))
    (OUT/"performance_report.md").write_text(report,encoding="utf8")
    print(df.to_string(index=False))


def evaluate(api,manager,live=False,authorized=False):
    """Pass an explicitly authorized provider instance only for future live checks."""
    mode = api.health_check()["conversation_provider"]
    if live:
        if not authorized or mode not in ("openai","ollama"):
            raise ValueError("Explicit live authorization and a configured API are required")
    elif mode!="rule_based":
        raise ValueError("Offline evaluation requires rule_based")
    dest = OUT/("live_"+mode) if live else OUT
    dest.mkdir(exist_ok=True,parents=True)
    scenarios = read(ROOT/"tests/scenarios/conversation_scenarios.json")
    counters = Counter(dict.fromkeys(["hard_filter_violations","invalid_movie_ids","invented_titles",
        "unsupported_claims","cross_session_leaks","manual_review","duplicates"],0))
    turns,times,results = [],[],[]
    for repeat in range(1,4 if live else 2):
        for case in scenarios:
            state = api.create_session(**case["initial_state"])
            sid = state["session_id"]
            guard = api.create_session()
            failures = []
            for n,t in enumerate(case["turns"],1):
                previous = state["last_recommendation_ids"]
                pos = dict(zip(["first","second","third"],previous))
                start = perf_counter()
                answer = api.send_chat_message(sid,t["message"])
                dt = (perf_counter()-start)*1000
                times.append(dt)
                state = api.get_session(sid)
                values = {**state["active_preferences"],**state["active_filters"]}
                observed = ConversationState(session_id=sid,user_id=state["user_id"],**values)
                items = [RecommendationResponse(**{k:r[k] for k in RecommendationResponse.model_fields})
                         for r in answer["recommendations"]]
                errors = violations(manager,observed,items)
                if api.get_session(guard["session_id"])!=guard:
                    errors["cross_session_leaks"]+=1
                counters.update(errors)
                issues = list(errors)
                for key,expected in t["expected_state"].items():
                    if isinstance(expected,list):
                        expected = [pos.get(i,i) for i in expected]
                    if getattr(observed,key)!=expected:
                        issues.append(key)
                forbidden = set(previous if "previous" in t["forbidden_results"] else
                                [pos.get(i,i) for i in t["forbidden_results"]])
                if len(items)!=t["required_results"] or forbidden.intersection(r.movieId for r in items):
                    issues.append("returned items")
                if answer["needs_clarification"]!=t["clarify"] or t["contains"] not in answer["message"] or answer["warnings"]:
                    issues.append("clarification or provider")
                if any(answer["active_filters"].get(k)!=v for k,v in state["active_filters"].items()):
                    issues.append("session mismatch")
                actual = dict(state=values,ids=[r.movieId for r in items],message=answer["message"],
                    clarification=answer["needs_clarification"],provider=answer["provider_used"])
                turns.append(dict(scenario=case["id"],category=case["category"],run=repeat,turn=n,
                    expected=t,actual=actual,elapsed_ms=round(dt,3),issues=issues))
                failures.extend(issues)
            results.append(dict(scenario=case["id"],run=repeat,passed=not failures,issues=failures))
    passed = sum(r["passed"] for r in results)
    summary = dict(mode=mode,total=len(results),passed=passed,failed=len(results)-passed,
        pass_percentage=round(100*passed/len(results),2),**counters,turns=len(turns),
        average_ms=round(float(np.mean(times)),3),p95_ms=round(float(np.percentile(times,95)),3))
    write(dest/"conversation_results.json",dict(summary=summary,results=results,turns=turns))
    pd.DataFrame(turns).to_csv(dest/"conversation_results.csv",index=False)
    failures = [str(r) for r in results if not r["passed"]]
    report = "# HTTP conversation checks\n\n"+"\n".join(f"- {k} = {v}" for k,v in summary.items())
    report += "\n\n## Failures\n\n"+("\n".join(failures) or "No scripted failures.")
    report += ("\n\nChecks cover catalog identity, filters, counts, source genres, explanation templates and an independent sentinel session. "
               "See the JSON for expected and actual state on every scripted turn. Timings include HTTP after startup. "
               "Provider labels indicate the actual parser for each turn. Scripted success does not measure subjective movie quality.")
    (dest/"conversation_evaluation.md").write_text(report,encoding="utf8")
    print(summary)
    if passed<.9*len(results) or any(counters.values()):
        raise AssertionError(failures)
    return summary
