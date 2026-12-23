"""Macro-average validation rankings without sampled negatives."""
import pandas as pd
from .metrics import precision_at_k, recall_at_k, dcg_at_k, ndcg_at_k, catalog_coverage


def evaluate_model(model, train: pd.DataFrame, validation: pd.DataFrame,
                   catalog_size: int, k: int = 10) -> tuple[dict, pd.DataFrame]:
    """Require five training events and one relevant holdout per viewer."""
    sizes = train.groupby("userId").size()
    positives = validation[validation.rating >= 4]
    rows, lists = [], []
    metrics = [precision_at_k, recall_at_k, dcg_at_k, ndcg_at_k]
    names = [f.__name__[:-1] + str(k) for f in metrics]
    for uid, group in positives.groupby("userId"):
        if sizes.get(uid, 0) < 5:
            continue
        truth = set(group.movieId)
        ranked = model.recommend(uid, k).movieId.tolist()
        lists.append(ranked)
        rows.append([uid, len(truth), *[f(ranked, truth, k) for f in metrics]])
    users = pd.DataFrame(rows, columns=["userId", "relevant", *names])
    summary = {name: float(users[name].mean()) if rows else 0.0 for name in names}
    summary.update(eligible_users=len(rows), catalog_coverage=catalog_coverage(lists, catalog_size))
    return summary, users
