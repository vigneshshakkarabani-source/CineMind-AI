"""Deterministic grid search with one resumable artifact per completed trial."""
from itertools import product
from time import perf_counter
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, save_npz
from tqdm import tqdm
from src.models.collaborative import CollaborativeFilteringRecommender
from src.models.content_based import ContentBasedRecommender
from src.models.hybrid import HybridRecommender
from src.utils.model_utils import ART,OUT,save_checked,load_checked,write,identity

GRID = list(product([20,50],[.005,.01],[.02,.05]))


def collaborative(train,val,movies,validation,quick=False):
    folder = ART/"collaborative"
    cache = folder/"trials"
    cache.mkdir(parents=True,exist_ok=True)
    trials = []
    key = identity()
    best = None
    for factors,rate,reg in tqdm(GRID[:1] if quick else GRID,desc="Factor trials"):
        model = CollaborativeFilteringRecommender(factors,rate,reg,maximum_epochs=2 if quick else 50)
        path = cache/f"{factors}_{rate}_{reg}.joblib"
        if path.exists() and not quick:
            try:
                cached = load_checked(path,key)
                if cached.config==model.config:
                    model = cached
            except (ValueError,EOFError):
                pass
        if not hasattr(model,"history"):
            model.fit(train,movies,val,validation.evaluate)
            if not quick:
                save_checked(model,path,key)
        record = model.history[model.best_epoch-1]
        trials.append(dict(**model.config,**record,best_epoch=model.best_epoch,
                           training_time_seconds=model.seconds))
        if best is None or record["ndcg_at_10"]>best.history[best.best_epoch-1]["ndcg_at_10"]:
            best = model
    if not quick:
        pd.DataFrame(trials).to_csv(OUT/"collaborative_experiments.csv",index=False)
        for name in best.arrays:
            np.save(folder/(name+".npy"),getattr(best,name))
        for name in ["user_mapping","movie_mapping"]:
            write(folder/(name+".json"),getattr(best,name))
        pd.DataFrame(best.history).to_csv(folder/"training_history.csv",index=False)
        persist(best,folder,key)
        restored = load_checked(folder/"model.joblib",key)
        uid = int(train.userId.iloc[0])
        np.testing.assert_array_equal(best.score_candidates(uid),restored.score_candidates(uid))
        pd.testing.assert_frame_equal(best.recommend(uid),restored.recommend(uid))
    return best


def persist(model,folder,key):
    folder.mkdir(parents=True,exist_ok=True)
    save_checked(model,folder/"model.joblib",key)
    write(folder/"config.json",dict(**key,**model.config))


def content_model(train,movies,quick):
    start = perf_counter()
    content = ContentBasedRecommender().fit(train,movies)
    content.seconds = perf_counter()-start
    content.config = dict(features="binary genres",threshold=4,tie_break="movieId ascending")
    if not quick:
        folder = ART/"content_based"
        persist(content,folder,identity())
        save_npz(folder/"movie_features.npz",csr_matrix(content.features))
        write(folder/"genre_vocabulary.json",content.vocabulary)
        write(folder/"movie_mapping.json",content.index)
    return content


def hybrid_model(train,movies,cf,content,validation,quick):
    start = perf_counter()
    hybrid = HybridRecommender().fit(train,movies,cf,content)
    endpoints = {0.:content,1.:cf}
    trials = hybrid.tune_weights(lambda h:validation.evaluate(h,reference=endpoints.get(h.alpha)))
    hybrid.seconds = perf_counter()-start
    hybrid.config = dict(alpha=hybrid.alpha,best_interior=hybrid.interior)
    if not quick:
        folder = ART/"hybrid"
        persist(hybrid,folder,identity())
        write(folder/"best_weight.json",hybrid.config)
        pd.DataFrame(trials).to_csv(OUT/"hybrid_weight_experiments.csv",index=False)
    return hybrid
