"""Phase 3 validation-only benchmark. Run from the project root."""
import argparse
import logging
from datetime import datetime,timezone
from time import perf_counter
import numpy as np
import pandas as pd
from src.models.popularity import PopularityRecommender
from src.evaluation.evaluate_models import Validation
from src.evaluation.training import collaborative,content_model,hybrid_model,GRID
from src.utils.model_utils import (ROOT,DATA,ART,OUT,REPORT,DIRECTIONS,identity,load_inputs,
                                   read,write,load_checked)


def verify(train,val,movies,read_only=False):
    """Count reserved rows without parsing test labels."""
    with (DATA/"test.csv").open("rb") as stream:
        reserved = sum(1 for _ in stream)-1
    if (len(train),len(val),reserved,train.userId.nunique(),len(movies))!=(81493,9568,9775,610,9742):
        raise ValueError("Expected verified Phase 2 strict-floor partitions")
    last = train.groupby("userId").timestamp.max()
    first = val.groupby("userId").timestamp.min()
    if (last.loc[first.index]>=first).any() or pd.concat([train,val]).duplicated(["userId","movieId"]).any():
        raise ValueError("Overlapping holdout")
    pop = PopularityRecommender.load_model(ART/"popularity_model.pkl")
    if read_only:
        old = read(REPORT/"model_comparison.json")
        pop.seconds = next(x["training_time_seconds"] for x in old if x["model"]=="popularity")
        counts = train[train.rating>=4].movieId.value_counts()
        if (pop.seen!=train.groupby("userId").movieId.agg(set).to_dict() or
            not np.array_equal(pop.ids,np.sort(movies.movieId)) or
            not np.array_equal(pop.votes,counts.reindex(pop.ids,fill_value=0).values)):
            raise ValueError("Stale baseline")
    else:
        start = perf_counter()
        fresh = PopularityRecommender().fit(train,movies)
        pop.seconds = perf_counter()-start
        if (fresh.seen!=pop.seen or fresh.index!=pop.index or fresh.titles!=pop.titles or
            fresh.genres!=pop.genres or not np.array_equal(fresh.votes,pop.votes)):
            raise ValueError("Stale Phase 2 popularity model")
    validation = Validation(train,val,pop)
    expected = read(REPORT/"baseline_results.json")
    for k,v in validation.evaluate(pop).items():
        if not np.isclose(v,expected[k],rtol=0,atol=1e-12):
            raise ValueError("Phase 2 mismatch "+k)
    return pop,validation


def benchmark(models,validation):
    rows = []
    for name,model in models.items():
        logging.info("Timing %s",name)
        stats,users = validation.evaluate(model,timed=True)
        users.to_csv(OUT/f"{name}_per_user.csv",index=False)
        path = ART/"popularity_model.pkl" if name=="popularity" else ART/DIRECTIONS[name]/"model.joblib"
        rows.append(dict(model=name,**stats,split="validation",training_time_seconds=model.seconds,
                         model_size_mb=path.stat().st_size/1e6))
        if name=="collaborative":
            checkpoint = model.history[model.best_epoch-1]
            rows[-1]["validation_rmse"] = checkpoint["rmse"]
            if not np.isclose(checkpoint["ndcg_at_10"],stats["ndcg_at_10"]):
                raise ValueError("Checkpoint mismatch")
        if name=="content":
            pd.DataFrame([rows[-1]]).to_csv(OUT/"content_based_results.csv",index=False)
    baseline = rows[0]["ndcg_at_10"]
    for row in rows:
        improvement = row["ndcg_at_10"]-baseline
        row.update(absolute_ndcg_improvement=improvement,
                   relative_ndcg_improvement_percent=100*improvement/baseline)
    frame = pd.DataFrame(rows)
    frame.to_csv(REPORT/"model_comparison.csv",index=False)
    write(REPORT/"model_comparison.json",rows)
    best = max(rows,key=lambda r:r["ndcg_at_10"])
    cf,h = models["collaborative"],models["hybrid"]
    params = {name:getattr(m,"config",{"threshold":4}) for name,m in models.items()}
    params["collaborative"] = dict(cf.config,best_epoch=cf.best_epoch)
    selection = dict(**identity(),model=best["model"],selection_metric="ndcg_at_10",
        validation_score=best["ndcg_at_10"],selected_hyperparameters=params[best["model"]],
        hybrid_weight=h.alpha,random_seed=42,evaluation_date=datetime.now(timezone.utc).isoformat(),
        rationale="Maximum macro validation NDCG@10. Prefer standalone on an endpoint tie.")
    write(OUT/"best_model.json",selection)
    write(ROOT/"config/model_config.json",dict(selection=selection,models=params,grid=GRID,
          weights=[0,.25,.5,.75,1],batch_size=128,protocol=dict(split="validation",k=10,
          minimum_history=5,positive_threshold=4,min_positive=1,candidates="all unseen")))
    print(frame.to_string(index=False),flush=True)
    return frame


def main():
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--model",choices=list(DIRECTIONS))
    for name in ["quick","evaluate-only","generate-reports"]:
        group.add_argument("--"+name,action="store_true")
    args = parser.parse_args()
    for path in [OUT,ROOT/"config",REPORT/"figures"]:
        path.mkdir(parents=True,exist_ok=True)
    train,val,movies = load_inputs()
    pop,validation = verify(train,val,movies,args.evaluate_only or args.generate_reports)
    logging.info("Strict-floor Phase 2 verified for %d users",len(validation.cases))
    if args.generate_reports:
        from src.evaluation.reporting import generate
        return generate(train,val)
    if args.evaluate_only:
        models = {k:load_checked(ART/d/"model.joblib",identity()) for k,d in DIRECTIONS.items()}
    else:
        if args.model=="content":
            content_model(train,movies,False)
            return
        cf = collaborative(train,val,movies,validation,args.quick)
        if args.model=="collaborative":
            return
        content = content_model(train,movies,args.quick)
        hybrid = hybrid_model(train,movies,cf,content,validation,args.quick)
        if args.model=="hybrid":
            return
        models = dict(collaborative=cf,content=content,hybrid=hybrid)
    if args.quick:
        print("SMOKE TEST ONLY",validation.evaluate(models["hybrid"]))
        return
    benchmark(dict(popularity=pop,**{k:models[k] for k in ("collaborative","content","hybrid")}),validation)
    from src.evaluation.reporting import generate
    generate(train,val)


if __name__=="__main__":
    main()
