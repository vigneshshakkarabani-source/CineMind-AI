"""Scripted synthetic prompts only. No production conversations are persisted."""
from collections import Counter
from time import perf_counter
import numpy as np
import pandas as pd
from src.utils.model_utils import ROOT, REPORT, read, write
from src.conversation.response_generator import explain_chat

OUT = REPORT/"conversation"
DEMO = ["I liked Shutter Island.","Only films from 2000 onward.","Skip horror.","I have seen the first one.","Why did you pick the next film?","Actually, horror is fine.","Show me something different.","Start over."]


def violations(manager,state,items):
    """Independent checks on IDs, metadata, exclusions and templated claims."""
    errors = Counter()
    blocked = set(manager.engine.pop.seen.get(state.user_id,()))
    for key in ("liked","disliked","seen","skipped","excluded","seed"):
        blocked.update(getattr(state,key+"_movie_ids"))
    ids = [r.movieId for r in items]
    if len(set(ids))!=len(ids):
        errors["duplicates"] += 1
    for r in items:
        row = manager.engine.get_movie_details(r.movieId)
        if row is None:
            errors["invalid_movie_ids"] += 1
            continue
        genres = set(row["genres"])
        required = set(state.required_genres)
        year = manager.titles.years[r.movieId]
        if row["title"]!=r.title:
            errors["invented_titles"] += 1
        if (r.movieId in blocked or genres.intersection(state.excluded_genres)
            or (required and not (required<=genres if state.genre_logic=="AND" else required&genres))
            or (state.minimum_year and (not year or year<state.minimum_year))
            or (state.maximum_year and (not year or year>state.maximum_year))):
            errors["hard_filter_violations"] += 1
        e = r.evidence
        valid = (set(r.genres)==genres and r.year==year==e["year"] and
                 row["positive_count"]==e["positive_count"] and
                 set(e["matching_preferences"])==genres.intersection(state.preferred_genres) and
                 set(e["required_matches"])==genres.intersection(required))
        if "source_movie_id" in e:
            i = e["source_movie_id"]
            src = manager.engine.get_movie_details(i)
            valid = (valid and src and i in state.seed_movie_ids+state.liked_movie_ids and
                     e["liked_source"]==(i in state.liked_movie_ids) and src["title"]==e["source_title"] and
                     set(e["shared_genres"])==genres.intersection(src["genres"]))
        if not valid:
            errors["unsupported_claims"] += 1
        if r.explanation!=explain_chat(e):
            errors["manual_review"] += 1
    return errors


def run_demo(manager):
    sid = manager.start_session()
    lines = ["# Eight scripted offline turns","Fixed demonstration prompts only. No session identifiers."]
    previous = []
    for n,text in enumerate(DEMO,1):
        r = manager.chat(sid,text)
        state = manager.sessions.get_session(sid)
        ids = [v.movieId for v in r.recommendations]
        if violations(manager,state,r.recommendations):
            raise ValueError(f"Invalid recommendation in demo turn {n}")
        checks = {1:state.liked_movie_ids==[74458],2:state.minimum_year==2000,
            3:state.excluded_genres==["Horror"],4:bool(previous) and previous[0] in state.seen_movie_ids,
            5:r.needs_clarification and state.last_recommendation_ids==previous,
            6:not state.excluded_genres and state.minimum_year==2000 and 74458 in state.seed_movie_ids,
            7:not set(previous)&set(ids),8:not state.last_recommendation_ids and not state.conversation_history}
        if not checks[n] or (n not in (5,8) and len(ids)!=10):
            raise ValueError(f"Unexpected demo behavior at turn {n}")
        lines.extend([f"## Turn {n}","**Viewer** "+text,"**Assistant** "+r.message,
                      "Filters "+str(r.active_filters)])
        if r.clarification_options:
            lines.append("Choices in displayed order\n\n"+"\n".join(f"{i}. {t}" for i,t in enumerate(r.clarification_options,1)))
        if ids:
            lines.append("|Rank|ID|Title|Score|Why|\n|---|---|---|---|---|\n"+"\n".join(
                f"|{x.rank}|{x.movieId}|{x.title}|{x.score:.4f}|{x.explanation}|" for x in r.recommendations))
        print(n,r.intent,r.message,ids[:3])
        previous = state.last_recommendation_ids
    manager.end_session(sid)
    OUT.mkdir(exist_ok=True)
    (OUT/"demo_transcript.md").write_text("\n\n".join(lines),encoding="utf8")


def evaluate(manager,live=False,authorized=False):
    """Live repetitions require explicit caller authorization and separate output."""
    provider = manager.parser.provider
    if live and (not authorized or provider.name=="rule_based" or not provider.health_check()):
        raise ValueError("Live evaluation requires explicit authorization and configured provider")
    if not live and provider.name!="rule_based":
        raise ValueError("Offline evaluation requires local parser")
    if live:
        from copy import copy
        manager = copy(manager)
        manager.parser = copy(manager.parser)
        manager.parser.force_provider = True
    out = OUT/("live_"+provider.name) if live else OUT
    out.mkdir(exist_ok=True,parents=True)
    suite = read(ROOT/"tests/scenarios/conversation_scenarios.json")
    records,times = [],[]
    counters = Counter(dict.fromkeys(["hard_filter_violations","invalid_movie_ids","invented_titles",
        "unsupported_claims","cross_session_leaks","manual_review","duplicates"],0))
    for repeat in range(3 if live else 1):
        for case in suite:
            sid = manager.start_session(**case["initial_state"])
            other = manager.start_session()
            frozen = manager.sessions.get_session(other)
            issues,used = [],[]
            for n,turn in enumerate(case["turns"],1):
                prior = manager.sessions.get_session(sid).last_recommendation_ids
                positions = dict(zip(["first","second","third"],prior))
                start = perf_counter()
                r = manager.chat(sid,turn["message"])
                times.append(1000*(perf_counter()-start))
                used.append(r.provider_used)
                state = manager.sessions.get_session(sid)
                rows = r.recommendations
                errors = violations(manager,state,rows)
                if manager.sessions.get_session(other)!=frozen:
                    errors["cross_session_leaks"] += 1
                counters.update(errors)
                issues.extend(f"Turn {n} {k}" for k in errors)
                for field,v in turn["expected_state"].items():
                    if isinstance(v,list):
                        v = [positions.get(i,i) for i in v]
                    if getattr(state,field)!=v:
                        issues.append(f"Turn {n} {field}")
                forbidden = set(prior if "previous" in turn["forbidden_results"] else
                                [positions.get(i,i) for i in turn["forbidden_results"]])
                if (len(rows)!=turn["required_results"] or r.needs_clarification!=turn["clarify"] or
                    turn["contains"] not in r.message or forbidden.intersection(x.movieId for x in rows)):
                    issues.append(f"Turn {n} response or exclusions")
                if r.warnings:
                    issues.append(f"Turn {n} warning")
            records.append(dict(scenario=case["id"],category=case["category"],repeat=repeat+1,
                passed=not issues,issues=", ".join(issues),providers=",".join(used)))
            manager.end_session(sid)
            manager.end_session(other)
    passed = sum(row["passed"] for row in records)
    summary = dict(mode="authorized live routing" if live else "offline rule_based",total=len(records),
        passed=passed,failed=len(records)-passed,**counters,turns=len(times),
        average_ms=round(float(np.mean(times)),3),p95_ms=round(float(np.percentile(times,95)),3))
    pd.DataFrame(records).to_csv(out/"scenario_results.csv",index=False)
    write(out/"scenario_results.json",dict(summary=summary,scenarios=records))
    report = "# Conversation checks\n\n"+"\n".join(f"- {k} = {v}" for k,v in summary.items())
    report += ("\n\nLatency covers complete turns after initialization. Checks compare item IDs, titles, filters, "
               "source genres, positive counts and exact explanation templates against the local catalog. "
               "Unrecognized phrasing needs manual review. Qualitative relevance and tone require human review. "
               "Provider names per turn distinguish rule routing from remote calls. Mock tests are separate.")
    (out/"evaluation_report.md").write_text(report,encoding="utf8")
    failures = [row["scenario"]+" "+row["issues"] for row in records if not row["passed"]]
    (out/"failure_cases.md").write_text("# Scenario failures\n\n"+("\n".join(failures) or
        "No scripted failures. Fuzzy names and ambiguous positions still require explicit confirmation."))
    print(summary,failures)
    return summary
