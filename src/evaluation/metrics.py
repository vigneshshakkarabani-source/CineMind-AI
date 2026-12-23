"""Binary ranking metrics for unique movie lists."""
from math import log2
from collections.abc import Sequence, Collection


def precision_at_k(ranked: Sequence[int], relevant: Collection[int], k: int = 10) -> float:
    return len(set(ranked[:k]).intersection(relevant)) / k if k > 0 else 0.0


def recall_at_k(ranked: Sequence[int], relevant: Collection[int], k: int = 10) -> float:
    truth = set(relevant)
    return len(truth.intersection(ranked[:k])) / len(truth) if truth and k > 0 else 0.0


def dcg_at_k(ranked: Sequence[int], relevant: Collection[int], k: int = 10) -> float:
    """Discount binary hits using one-based ranks."""
    truth = set(relevant)
    return sum(1 / log2(i+2) for i, x in enumerate(ranked[:max(0, k)]) if x in truth)


def ndcg_at_k(ranked: Sequence[int], relevant: Collection[int], k: int = 10) -> float:
    truth = set(relevant)
    ideal = dcg_at_k(list(truth), truth, k)
    return dcg_at_k(ranked, truth, k) / ideal if ideal else 0.0


def catalog_coverage(lists: list[list[int]], catalog_size: int) -> float:
    """Fraction of catalog shown to at least one eligible user."""
    return len({x for row in lists for x in row}) / catalog_size if catalog_size else 0.0
