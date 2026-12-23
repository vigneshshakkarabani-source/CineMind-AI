"""Publication charts for the validation benchmark."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from src.utils.model_utils import ART,REPORT,OUT


def figures(frame,train,users):
    sns.set_theme(style="whitegrid",font_scale=1.02)
    blue,teal,red = "#294B70","#008374","#AC4529"
    best = frame.ndcg_at_10.idxmax()
    colors = [teal if i==best else blue for i in frame.index]

    def finish(filename,title,x,y,zero=True):
        ax = plt.gca()
        ax.set_title(title,loc="left",weight="bold",pad=15,color=blue)
        ax.set(xlabel=x,ylabel=y)
        if zero and ax.get_ylim()[0]>=0:
            ax.set_ylim(bottom=0)
        sns.despine()
        plt.tight_layout()
        plt.savefig(REPORT/"figures"/(filename+".png"),dpi=300,bbox_inches="tight")
        plt.close()

    for filename,col,label in [
        ("14_model_ndcg_comparison","ndcg_at_10","NDCG@10"),
        ("15_model_precision_comparison","precision_at_10","Precision@10"),
        ("16_model_recall_comparison","recall_at_10","Recall@10"),
        ("17_catalog_coverage_comparison","catalog_coverage","Catalog coverage@10"),
        ("23_improvement_over_baseline","relative_ndcg_improvement_percent","NDCG lift (%)")]:
        fig,ax = plt.subplots(figsize=(8,4.8))
        bars = ax.bar(frame.model,frame[col],color=[red if v<0 else c for v,c in zip(frame[col],colors)])
        ax.bar_label(bars,fmt="%.4f",padding=4)
        ax.margins(y=.2)
        ax.axhline(0,color=blue,lw=.8)
        if filename.startswith("23"):
            ax.set_ylim(top=max(12,frame[col].max()*1.3))
            ax.set_xlabel("")
        finish(filename,label+" on validation","Relative to popularity" if filename.startswith("23") else "Teal indicates the NDCG winner",label)
    history = pd.read_csv(ART/"collaborative/training_history.csv")
    weights = pd.read_csv(OUT/"hybrid_weight_experiments.csv")
    for data,x,y,file,title,xlabel,ylabel in [
        (history,"epoch","training_loss","18_collaborative_training_loss","Observed training error","Epoch","Mean squared error"),
        (history,"epoch","ndcg_at_10","19_validation_ndcg_by_epoch","Validation checkpoints","Epoch","NDCG@10"),
        (weights,"alpha","ndcg_at_10","20_hybrid_weight_comparison","Rank fusion on validation","Collaborative weight","NDCG@10")]:
        points = data.dropna(subset=[y])
        fig,ax = plt.subplots(figsize=(8,4.8))
        ax.plot(points[x],points[y],color=blue,marker="o")
        row = points.loc[points[y].idxmin() if y=="training_loss" else points[y].idxmax()]
        ax.scatter(row[x],row[y],color=teal,s=100,zorder=5)
        ax.annotate(f"{row[y]:.5f}",(row[x],row[y]),xytext=(0,10),textcoords="offset points",ha="center")
        ax.margins(x=.12,y=.25)
        finish(file,title,xlabel,ylabel)
    trials = pd.read_csv(OUT/"collaborative_experiments.csv")
    fig,ax = plt.subplots(figsize=(9,5))
    labels = [f"{r.latent_factors} / {r.learning_rate} / {r.regularization}" for r in trials.itertuples()]
    bars = ax.barh(labels,trials.ndcg_at_10,color=[teal if i==trials.ndcg_at_10.idxmax() else blue for i in trials.index])
    ax.bar_label(bars,fmt="%.5f",padding=4)
    ax.margins(x=.2)
    finish("21_hyperparameter_comparison","Best validation checkpoint per trial","NDCG@10","Factors / step / penalty")
    ax = frame.set_index("model")[["median_inference_ms","average_inference_ms","p95_inference_ms"]].plot.bar(
        figsize=(10,5),rot=0,color=[blue,teal,red],width=.8)
    for bar in ax.containers:
        ax.bar_label(bar,fmt="%.2f",padding=2,fontsize=9)
    ax.margins(y=.25)
    ax.legend(["Median","Mean","P95"],loc="upper left",ncol=3)
    finish("22_inference_time_comparison","End-to-end recommendation latency","Model","Milliseconds per user")
    fig,ax = plt.subplots(figsize=(9,5))
    for name in frame.model:
        values = users[name]
        ax.step(np.sort(values),np.arange(1,len(values)+1)/len(values),
                label=f"{name} ({values.eq(0).mean():.1%} zero)",where="post")
    ax.legend(loc="lower right")
    ax.set_xlim(0,1)
    finish("24_per_user_ndcg_distribution","Cumulative distribution of validation rankings","Per-user NDCG@10","Fraction at or below score")
    groups = pd.qcut(train.groupby("userId").size().reindex(users.index),4,duplicates="drop")
    means = users.groupby(groups,observed=True).mean()
    ax = means.plot.bar(figsize=(12,5.5),rot=0,color=[blue,red,"#927143",teal],width=.84)
    for bar in ax.containers:
        ax.bar_label(bar,fmt="%.3f",fontsize=8,rotation=90,padding=4)
    ax.margins(y=.4)
    ax.legend(ncol=4,loc="upper right")
    finish("25_model_performance_by_user_activity","Ranking quality by training activity","Training ratings per viewer (quartiles)","Mean NDCG@10")
