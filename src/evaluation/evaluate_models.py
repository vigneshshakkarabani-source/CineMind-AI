"""Exact validation, with fast score-only checkpoints and end-to-end timing."""
from time import perf_counter
import numpy as np
import pandas as pd
from src.models.base import top
from .metrics import precision_at_k,recall_at_k,ndcg_at_k,catalog_coverage


class Validation:
    def __init__(self,train,val,pop):
        self.catalog = pop.ids
        self.cases = []
        for uid,events in val[val.rating>=4].groupby("userId"):
            if len(pop.seen.get(uid,()))>=5:
                self.cases.append((uid,set(events.movieId),pop.candidates(uid)))
        if not self.cases:
            raise ValueError("No eligible users")

    def evaluate(self,model,timed=False,reference=None):
        records, lists = [],[]
        for uid,truth,rows in self.cases:
            if timed:
                start = perf_counter()
                output = model.recommend(uid)
                elapsed = (perf_counter()-start)*1000
                ranked = output.movieId.tolist()
                fallback = any(e.get("fallback") or (getattr(model,"alpha",0)<1 and e.get("content_fallback")) for e in output.evidence)
            else:
                scores,_ = model.components(uid,rows)
                ranked = self.catalog[rows[top(scores,10)]].tolist()
                elapsed,fallback = 0.,False
                if reference is not None:
                    original = reference.components(uid,rows)[0]
                    if not np.array_equal(top(scores,10),top(original,10)):
                        raise ValueError("Hybrid endpoint changed ranking")
            lists.append(ranked)
            records.append(dict(userId=uid,relevant=len(truth),precision_at_10=precision_at_k(ranked,truth),
                recall_at_10=recall_at_k(ranked,truth),ndcg_at_10=ndcg_at_k(ranked,truth),
                inference_ms=elapsed,fallback=fallback))
        frame = pd.DataFrame(records)
        summary = {k:float(frame[k].mean()) for k in ["precision_at_10","recall_at_10","ndcg_at_10"]}
        summary.update(eligible_users=len(frame),catalog_coverage=catalog_coverage(lists,len(self.catalog)))
        if timed:
            summary.update(average_inference_ms=float(frame.inference_ms.mean()),
                median_inference_ms=float(frame.inference_ms.median()),
                p95_inference_ms=float(frame.inference_ms.quantile(.95)),fallback_users=int(frame.fallback.sum()))
            return summary,frame
        return summary
