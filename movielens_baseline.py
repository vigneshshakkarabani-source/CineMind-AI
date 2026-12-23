"""Train and report the validation baseline from a MovieLens CSV folder."""
import json
import sys
from pathlib import Path
import pandas as pd
from src.loading import ROOT, RAW, load_tables, fetch
from src.audit import audit
from src.feature_engineering import movie_features, rating_features, training_stats
from src.data_split import chronological_split
from src.models.popularity import PopularityRecommender
from src.evaluation.evaluate_baseline import evaluate_model

REPORT = ROOT / "reports"
DATA = ROOT / "data/processed"
ART = ROOT / "artifacts"


def validated(folder: Path = RAW) -> dict:
    fetch(folder)
    tables = load_tables(folder)
    ok, report = audit(tables)
    if not ok:
        raise ValueError(report)
    return tables


def baseline(tables: dict) -> dict:
    """Persist features and splits, fit on train, score validation only."""
    for directory in [REPORT, DATA, ART]:
        directory.mkdir(parents=True, exist_ok=True)
    movies, genres = movie_features(tables["movies"])
    events = rating_features(tables["ratings"])
    parts = chronological_split(events)
    splits = dict(zip(["train", "validation", "test"], parts))
    train, val, _ = parts
    film, user = training_stats(train, movies)
    for name, frame in dict(splits, movies_processed=movies, movies_genres=genres,
                            ratings_processed=events, movie_stats_train=film,
                            user_stats_train=user).items():
        frame.to_csv(DATA / f"{name}.csv", index=False)
    counts = {key: len(value) for key, value in splits.items()}
    split_text = ("Per user, sort distinct times and floor the 80% and 90% cumulative "
                  "group boundaries. Ties stay together, so row shares vary. "
                  "Strict chronology, exact record conservation and unique pairs verified. "
                  "Test is reserved for Phase 6.\n\n")
    for (key, n), ref in zip(counts.items(), [81493, 9626, 9717]):
        split_text += f"- {key} {n:,} rows (reference {ref:,}, difference {n-ref:+d})\n"
    groups = events.groupby("userId").timestamp.nunique()
    short = groups[groups * 8 // 10 == groups * 9 // 10]
    tail = events.loc[events.userId.isin(short.index), ["userId", "timestamp"]]
    last = tail[tail.timestamp == tail.groupby("userId").timestamp.transform("max")]
    split_text += (
        f"\nEqual cutoffs leave {len(short)} validation histories empty. Final group sizes "
        f"by user are {last.groupby('userId').size().to_dict()}, totaling {len(last)} rows. "
        "A minimum of one validation group for each such viewer would explain the planned "
        "counts but would change the floor rule. No rows were reassigned. "
        "This changes who can qualify and therefore the metric averages. "
        "The reference implementation was unavailable, so its policy is unconfirmed.\n")
    (REPORT / "data_split_report.md").write_text(
        f"# Chronological split of {len(events):,} ratings\n\n"+split_text, encoding="utf8")
    model = PopularityRecommender().fit(train, movies)
    scores, per_user = evaluate_model(model, train, val, len(movies))
    path = ART / "popularity_model.pkl"
    model.save_model(path)
    restored = PopularityRecommender.load_model(path)
    examples = []
    for uid in [None, *user.userId.head().tolist()]:
        rec = model.recommend(uid)
        pd.testing.assert_frame_equal(rec, restored.recommend(uid))
        if uid is not None:
            examples.append(f"## User {uid}\n\n" + "\n".join(
                f"{row.rank}. {row.title} ({row.score} positive votes)" for row in rec.itertuples()))
    meta = dict(model="popularity", training_rows=len(train), catalog_size=len(movies),
                threshold=4, order="score DESC, movieId ASC", split="train", k=10)
    (ART / "popularity_metadata.json").write_text(json.dumps(meta, indent=2))
    result = dict(model="popularity", **scores, split="validation")
    (REPORT / "baseline_results.json").write_text(json.dumps(result, indent=2))
    frame = pd.DataFrame([result])
    frame.to_csv(REPORT / "baseline_results.csv", index=False)
    per_user.to_csv(REPORT / "baseline_per_user.csv", index=False)
    comparison = REPORT / "model_comparison.csv"
    row = frame[["model","precision_at_10","recall_at_10","ndcg_at_10",
                 "catalog_coverage","eligible_users","split"]]
    if comparison.exists():
        old = pd.read_csv(comparison, float_precision="round_trip")
        row = pd.concat([old[~((old.model=="popularity") & (old.split=="validation"))], row])
    row.to_csv(comparison, index=False)
    references = dict(eligible_users=547, precision_at_10=.035649,
                      recall_at_10=.058993, ndcg_at_10=.059406)
    lines = ["# Popularity baseline", split_text,
             "Rank every catalog film by training votes of at least four stars, then ascending ID. "
             "Skip seen titles. No negative sampling. Average per-user metrics for viewers with "
             "five or more training events and at least one positive validation event. "
             "NDCG@10 is primary.",
             "|Metric|Actual|Plan|Difference at six decimals|\n|---|---:|---:|---:|\n" +
             "\n".join(f"|{key}|{scores[key]:.6f}|{ref:.6f}|{round(scores[key],6)-ref:+.6f}|"
                       for key, ref in references.items()),
             f"Catalog coverage {scores['catalog_coverage']:.3%}. Mean DCG@10 {scores['dcg_at_10']:.6f}.",
             "Counts are easy to explain and work for new users. All users share one ordering, "
             "so exposure favors hits and misses niche preferences. Phase 3 should compare "
             "personalized ranking and long-tail coverage on the same validation users.",
             *examples]
    (REPORT / "baseline_evaluation.md").write_text("\n\n".join(lines), encoding="utf8")
    return dict(counts, **result)


if __name__ == "__main__":
    print(baseline(validated(Path(sys.argv[1]) if len(sys.argv)>1 else RAW)))

