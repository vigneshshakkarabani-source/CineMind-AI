"""Observed-only biased matrix factorization with mini-batch SGD."""
from time import perf_counter
import numpy as np
from .base import BaseRecommender, top


class CollaborativeFilteringRecommender(BaseRecommender):
    name = "collaborative"
    arrays = ("user_bias","movie_bias","user_factors","movie_factors")

    def __init__(self,latent_factors=20,learning_rate=.005,regularization=.02,
                 maximum_epochs=50,evaluation_interval=5,patience=3,seed=42):
        self.config = {k:v for k,v in locals().items() if k!="self"}

    def fit(self,train,movies,validation=None,checkpoint=None):
        """Accumulate repeated indices without dropping updates. Keep best validation epoch."""
        start = perf_counter()
        super().fit(train,movies)
        c = self.config
        rng = np.random.default_rng(c["seed"])
        self.global_mean = float(train.rating.mean())
        self.user_mapping = {v:i for i,v in enumerate(sorted(train.userId.unique().tolist()))}
        self.movie_mapping = {v:i for i,v in enumerate(sorted(train.movieId.unique().tolist()))}
        self.lookup = np.array([self.movie_mapping.get(i,-1) for i in self.ids])
        u = train.userId.map(self.user_mapping).to_numpy()
        m = train.movieId.map(self.movie_mapping).to_numpy()
        y = train.rating.to_numpy(float)
        for axis, mapping in [("user",self.user_mapping),("movie",self.movie_mapping)]:
            setattr(self,axis+"_bias",np.zeros(len(mapping)))
            setattr(self,axis+"_factors",rng.normal(0,.05,(len(mapping),c["latent_factors"])))
        a,b,p,q = [getattr(self,key) for key in self.arrays]
        lr, reg = c["learning_rate"], c["regularization"]
        self.history = []
        best, stale = -np.inf, 0
        for epoch in range(1,c["maximum_epochs"]+1):
            order = rng.permutation(len(y))
            for offset in range(0,len(y),128):
                ix = order[offset:offset+128]
                i,j = u[ix],m[ix]
                x,z = p[i],q[j]
                err = y[ix]-self.global_mean-a[i]-b[j]-np.einsum("ij,ij->i",x,z)
                np.add.at(a,i,lr*(err-reg*a[i]))
                np.add.at(b,j,lr*(err-reg*b[j]))
                np.add.at(p,i,lr*(err[:,None]*z-reg*x))
                np.add.at(q,j,lr*(err[:,None]*x-reg*z))
            loss = np.mean((y-self.global_mean-a[u]-b[m]-np.einsum("ij,ij->i",p[u],q[m]))**2)
            if not np.isfinite(loss):
                raise FloatingPointError("Divergent training loss")
            record = dict(epoch=epoch,training_loss=float(loss))
            self.history.append(record)
            if epoch%c["evaluation_interval"] and epoch!=c["maximum_epochs"]:
                continue
            if checkpoint:
                record.update(checkpoint(self))
            if validation is not None:
                pred = [self.predict_rating(r.userId,r.movieId) for r in validation.itertuples()]
                record["rmse"] = float(np.sqrt(np.mean((validation.rating-np.array(pred))**2)))
            score = record.get("ndcg_at_10",-loss)
            if score>best:
                best, stale, self.best_epoch = score,0,epoch
                state = [arr.copy() for arr in (a,b,p,q)]
            else:
                stale += 1
                if stale>=c["patience"]:
                    break
        for key,value in zip(self.arrays,state):
            setattr(self,key,value)
        self.seconds = perf_counter()-start
        return self

    def predict_rating(self,user_id,movie_id):
        i,j = self.user_mapping.get(user_id), self.movie_mapping.get(movie_id)
        if i is None or j is None:
            count = self.votes[self.index[movie_id]] if movie_id in self.index else 0
            return .5+4.5*count/max(1,self.votes.max())
        return float(self.global_mean+self.user_bias[i]+self.movie_bias[j]+
                     self.user_factors[i]@self.movie_factors[j])

    def components(self,user_id,rows,**kwargs):
        i = self.user_mapping.get(user_id)
        scores = .5+4.5*self.votes/max(1,self.votes.max())
        if i is None:
            return scores[rows],dict(fallback="Unknown viewer, scaled popularity")
        learned = self.lookup>=0
        raw = self.global_mean+self.user_bias[i]+self.movie_bias+np.einsum(
            "ij,j->i",self.movie_factors,self.user_factors[i])
        scores[learned] = raw[self.lookup[learned]]
        return scores[rows],{}

    def evidence(self,uid,row,pos,context):
        if self.lookup[row]<0:
            return {"fallback":"Untrained film, scaled popularity"}
        return {"rating_estimate":self.predict_rating(uid,self.ids[row])} if not context else {}

    def get_similar_movies(self,movie_id,top_k=10):
        """Nearest learned movie vectors in cosine order."""
        if movie_id not in self.movie_mapping:
            return []
        f = self.movie_factors
        unit = f/np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-12)
        rows = np.flatnonzero((self.lookup>=0)&(self.ids!=movie_id))
        sims = unit[self.lookup[rows]]@unit[self.movie_mapping[movie_id]]
        return self.ids[rows[top(sims,top_k)]].tolist()
