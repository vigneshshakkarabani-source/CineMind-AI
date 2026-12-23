"""Measured case studies, comparison tables and model selection narrative."""
import numpy as np
import pandas as pd
from src.recommendation.engine import RecommendationEngine
from src.utils.model_utils import REPORT,OUT,read
from .plots import figures


def table(df):
    def cell(x):
        if pd.isna(x):
            return "-"
        return f"{x:.6f}" if isinstance(x,float) else str(x).replace("|","/")
    header = "|"+"|".join(df.columns)+"|\n"+"|---"*len(df.columns)+"|"
    return header+"\n"+"\n".join("|"+"|".join(map(cell,row))+"|" for row in df.itertuples(index=False,name=None))


def examples(engine,train):
    ids = {title:int(i) for i,title in zip(engine.pop.ids,engine.pop.titles)}
    seeds = ["Shutter Island (2010)","Toy Story (1995)","Matrix, The (1999)"]
    similar = []
    for title in seeds:
        for r in engine.find_similar_movies(ids[title]):
            similar.append(dict(seed=title,seed_id=ids[title],rank=r["rank"],movieId=r["movieId"],
                                title=r["title"],similarity=r["score"],shared_genres=", ".join(r["evidence"]["shared_genres"])))
    pd.DataFrame(similar).to_csv(OUT/"similar_movies_examples.csv",index=False)
    counts = train.groupby("userId").size()
    heavy,light = int(counts.idxmax()),int(counts.idxmin())
    actions = [int(i) for i in engine.pop.ranking.movieId if "Action" in engine.get_movie_details(i)["genres"]][:3]
    blocked = [r["movieId"] for r in engine.recommend(heavy,3)]
    cases = [("Most active",dict(user_id=heavy)),("Short history",dict(user_id=light)),
             ("Three action favorites",dict(favorite_movie_ids=actions)),
             ("Genre preferences",dict(preferred_genres=["Comedy","Romance"])),
             ("Shutter Island",dict(favorite_movie_ids=[ids[seeds[0]]])),
             ("No preferences",{}),("Unknown ID",dict(user_id=999999)),
             ("Explicit exclusions",dict(user_id=heavy,exclude_ids=blocked))]
    sections = ["# Eight offline recommendation cases"]
    for title,args in cases:
        items = engine.recommend(**args)
        uid = args.get("user_id")
        forbidden = engine.pop.seen.get(uid,set()).union(args.get("exclude_ids",[]),args.get("favorite_movie_ids",[]))
        result = {x["movieId"] for x in items}
        if result & forbidden or len(result)!=10 or not result.issubset(engine.pop.index):
            raise ValueError("Invalid examples")
        info = items[0]["evidence"]
        sections.append(f"## {title}\n\nInput `{args}`. Training history {len(engine.pop.seen.get(uid,()))}. "
                        f"Selected {items[0]['model']}. {info['selection']}. Fallback "
                        f"{info.get('fallback','none')}.\n\n"+table(pd.DataFrame([
                            {k:(", ".join(v) if k=="genres" else v) for k,v in x.items()
                             if k not in ("model","evidence")} for x in items])))
    (REPORT/"recommendation_examples.md").write_text("\n\n".join(sections),encoding="utf8")
    return sections[1]


def failures(users,train,val,engine):
    counts = train.groupby("userId").size().reindex(users.index)
    poor = (users.popularity-users.collaborative).idxmax()
    disagreement = (users.max(axis=1)-users.min(axis=1)).drop(poor).idxmax()
    sparse = counts[(users.content==0)].drop([poor,disagreement],errors="ignore").idxmin()
    sections = ["# Observed validation failure cases"]
    for label,uid in [("Collaborative loss against popularity",poor),
                      ("Widest remaining model disagreement",disagreement),
                      ("Short history and zero content hits",sparse)]:
        likes = val.loc[(val.userId==uid)&(val.rating>=4),"movieId"]
        predictions = engine.compare_models(uid)
        lines = []
        for name,items in predictions.items():
            hits = [r["movieId"] for r in items if r["movieId"] in set(likes)]
            lines.append(f"- {name} NDCG@10 {users.loc[uid,name]:.6f}, hits {hits}, first pick {items[0]['title']}")
        sections.append(f"## {label}\n\nUser {uid} has {counts[uid]} training events and {len(likes)} "
                        f"validation positives. Sample relevant IDs {likes.tolist()[:8]}.\n\n"+"\n".join(lines))
    sections.append("A global hit can outrank a viewer's actual interests, and fitted rating estimates can also miss popular choices. "
                    "Short histories supply few positive examples. Genres cannot distinguish films with identical vectors. "
                    "These examples show ranking misses, not proof of dislike or of a causal mechanism.")
    report = "\n\n".join(sections)
    (REPORT/"model_failure_analysis.md").write_text(report,encoding="utf8")
    return report


def generate(train,val):
    engine = RecommendationEngine()
    frame = pd.DataFrame(read(REPORT/"model_comparison.json"))
    users = pd.concat({name:pd.read_csv(OUT/f"{name}_per_user.csv",index_col="userId").ndcg_at_10
                       for name in frame.model},axis=1)
    if users.isna().any().any() or not np.allclose(users.mean(),frame.ndcg_at_10):
        raise ValueError("Unmatched validation cohorts or stale reports")
    figures(frame,train,users)
    example = examples(engine,train)
    errors = failures(users,train,val,engine)
    winner = frame.loc[frame.ndcg_at_10.idxmax()]
    intro = (f"{winner.model} wins at {winner.ndcg_at_10:.6f} validation NDCG@10, "
             f"{winner.relative_ndcg_improvement_percent:+.2f}% relative to popularity. "
             "Select the standalone model when a fusion endpoint ties it.")
    method = ("Fit on observed training ratings only. Rank all unseen titles for viewers with five training ratings "
              "and at least one validation positive (four stars or higher). Average top-ten metrics per user. "
              "The strict floor split leaves five histories without validation events. See [split details](data_split_report.md). "
              "Timings measure one local pass including evidence generation. Training times cover the selected trial "
              "including checkpoints, content construction or fusion tuning with fitted inputs. Sizes count serialized models in decimal MB.")
    comparison = "\n\n".join(["# Validation comparison",intro,method,table(frame)])
    (REPORT/"model_comparison.md").write_text(comparison,encoding="utf8")
    summary = ["# Phase 3 summary",intro,method,
        "Compare positive counts, biased matrix factorization, mean liked-genre cosine and weighted average percentile ranks.",
        table(frame),"## Collaborative search",table(pd.read_csv(OUT/"collaborative_experiments.csv")),
        "## Rank fusion",table(pd.read_csv(OUT/"hybrid_weight_experiments.csv")),
        example,errors.replace("# Observed","## Observed"),
        "## Limits and handoff",
        "Validation guided tuning, so these scores are not final generalization estimates. Per-user cutoffs differ in calendar time. "
        "Exposure bias, sparse feedback and identical genre vectors limit discovery. The offline engine accepts temporary preferences "
        "for Phase 4. Keep the selected settings fixed for Phase 6. No test performance was measured."]
    (REPORT/"phase3_summary.md").write_text("\n\n".join(summary),encoding="utf8")
