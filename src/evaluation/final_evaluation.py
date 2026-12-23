"""One-shot scoring. Reporting reads only the persisted evaluation."""
from time import perf_counter
import pandas as pd
from .final_training import OUT, DATA, PATHS, PROTOCOL, read, write, now, fingerprint, digest, load_final, check
from .metrics import precision_at_k, recall_at_k, ndcg_at_k

MANIFEST = OUT/'evaluation_manifest.json'
PRED = OUT/'test_predictions.csv'
USER = OUT/'test_per_user_metrics.csv'
RESULTS = OUT/'test_results.csv'
JSON = OUT/'test_results.json'


def saved():
    check()
    meta = read(MANIFEST)
    if meta['freeze']!=digest() or any(fingerprint(f)!=meta['files'][f.name] for f in (PRED,USER,RESULTS,JSON)):
        raise ValueError('Invalid evaluation bundle')
    return pd.read_csv(RESULTS),pd.read_csv(USER),pd.read_csv(PRED)


def evaluate():
    if MANIFEST.exists():
        print('Reusing',saved()[0].to_string(index=False))
        return
    if any(f.exists() for f in (PRED,USER,RESULTS,JSON)):
        raise RuntimeError('Partial evaluation. Review before proceeding.')
    models = load_final()
    path = DATA/'test.csv'
    if fingerprint(path)!=read(PROTOCOL)['test_sha256']:
        raise ValueError('Wrong holdout')
    pop = models['popularity']
    with (OUT/'scoring.lock').open('x') as lock:
        lock.write(now())
    test = pd.read_csv(path)
    predictions,users = [],[]
    for uid,events in test[test.rating>=4].groupby('userId'):
        history = pop.seen.get(uid,())
        if len(history)<5:
            continue
        truth = set(events.movieId)
        for name,model in models.items():
            start = perf_counter()
            rec = model.recommend(uid)
            ms = (perf_counter()-start)*1000
            ids = rec.movieId.tolist()
            if len(set(ids))!=10 or set(ids).intersection(history):
                raise ValueError('Invalid slate')
            for rank,i in enumerate(ids,1):
                predictions.append(dict(model=name,userId=uid,rank=rank,movieId=i,hit=int(i in truth)))
            users.append(dict(model=name,userId=uid,history=len(history),positives=len(truth),
                hits=len(set(ids)&truth),precision_at_10=precision_at_k(ids,truth),
                recall_at_10=recall_at_k(ids,truth),ndcg_at_10=ndcg_at_k(ids,truth),inference_ms=ms))
    pd.DataFrame(predictions).to_csv(PRED,index=False)
    pd.DataFrame(users).to_csv(USER,index=False)
    frame = pd.read_csv(USER)
    unique = pd.read_csv(PRED).groupby('model').movieId.nunique()
    rows = []
    for key,g in frame.groupby('model',sort=False):
        rows.append(dict(model=key,eligible_users=len(g),unique_movies=int(unique[key]),
            catalog_coverage=float(unique[key]/len(pop.ids)),artifact_bytes=PATHS[key].stat().st_size,
            mean_ms=g.inference_ms.mean(),median_ms=g.inference_ms.median(),p95_ms=g.inference_ms.quantile(.95),
            **g[['precision_at_10','recall_at_10','ndcg_at_10']].mean().to_dict()))
    results = pd.DataFrame(rows)
    baseline = rows[0]['ndcg_at_10']
    results['delta'] = results.ndcg_at_10-baseline
    results['percent'] = results.delta*100/baseline
    results.to_csv(RESULTS,index=False)
    write(JSON,results.to_dict('records'))
    write(MANIFEST,dict(freeze=digest(),completed=now(),files={
        f.name:fingerprint(f) for f in (PRED,USER,RESULTS,JSON)},models={k:fingerprint(f) for k,f in PATHS.items()}))
    print(results.to_string(index=False))

