"""Within-candidate average-rank fusion."""
import numpy as np
from scipy.stats import rankdata
from .base import BaseRecommender


class HybridRecommender(BaseRecommender):
    name = "hybrid"

    def __init__(self,alpha=.5):
        if not 0<=alpha<=1:
            raise ValueError("alpha outside [0,1]")
        self.alpha = alpha

    def fit(self,train,movies,collaborative,content):
        super().fit(train,movies)
        for model in [collaborative,content]:
            if not np.array_equal(self.ids,model.ids) or model.seen!=self.seen:
                raise ValueError("Incompatible candidate catalog or histories")
        self.cf,self.content = collaborative,content
        return self

    @staticmethod
    def normalize_scores(scores):
        return rankdata(scores,method="average")/max(1,len(scores))

    def calculate_hybrid_scores(self,cf,content):
        if len(cf)!=len(content):
            raise ValueError("Misaligned candidates")
        return self.alpha*self.normalize_scores(cf)+(1-self.alpha)*self.normalize_scores(content)

    def components(self,user_id,rows,**kwargs):
        cs,ctx = self.content.components(user_id,rows,**kwargs)
        if user_id not in self.seen:
            return cs,dict(cold=True,content=ctx, fallback=ctx.get("fallback"))
        raw,_ = self.cf.components(user_id,rows)
        a = self.alpha*self.normalize_scores(raw)
        b = (1-self.alpha)*self.normalize_scores(cs)
        return a+b,dict(content=ctx,raw=raw,a=a,b=b)

    def evidence(self,uid,row,pos,context):
        info = self.content.evidence(uid,row,pos,context["content"])
        if context.get("cold"):
            return dict(info,cf_contribution=0.,content_contribution=info.get("cosine",0.),
                        strategy="content" if info else "popularity")
        return dict(info,collaborative_score=float(context["raw"][pos]),
                    cf_contribution=float(context["a"][pos]),content_contribution=float(context["b"][pos]),
                    content_fallback=context["content"].get("fallback"))

    def recommend_for_new_user(self,**kwargs):
        return self.content.recommend(None,**kwargs)

    def tune_weights(self,evaluate):
        results = []
        for alpha in (0.,.25,.5,.75,1.):
            self.alpha = alpha
            results.append(dict(alpha=alpha,**evaluate(self)))
        self.alpha = max(results,key=lambda r:r["ndcg_at_10"])["alpha"]
        self.interior = max(results[1:-1],key=lambda r:r["ndcg_at_10"])["alpha"]
        return results
