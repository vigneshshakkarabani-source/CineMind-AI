from math import log2
import pytest
from src.evaluation.metrics import (precision_at_k,recall_at_k,dcg_at_k,
                                    ndcg_at_k,catalog_coverage)


def test_hand_calculation():
    ranked, truth = [2,1,3,4], {1,3,4}
    assert precision_at_k(ranked,truth,3)==2/3
    assert recall_at_k(ranked,truth,3)==2/3
    gain = 1/log2(3)+.5
    assert dcg_at_k(ranked,truth,3)==pytest.approx(gain)
    assert ndcg_at_k(ranked,truth,3)==pytest.approx(gain/(1+gain))
    assert ndcg_at_k([1,2],{1,2})==1
    assert precision_at_k([1],{1})==.1
    assert catalog_coverage([[1,2],[2,3]],4)==.75


@pytest.mark.parametrize("metric",[precision_at_k,recall_at_k,dcg_at_k,ndcg_at_k])
def test_zeros(metric):
    assert metric([],set())==metric([1],{2})==metric([],{2})==0
