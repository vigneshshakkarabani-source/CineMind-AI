"""Descriptive analysis and exhibits. No holdout file or ranking calls."""
import itertools
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .final_training import OUT, DATA, REPORT, read

FIG = OUT/'figures'


def table(df):
    return '| '+' | '.join(map(str,df.columns))+' |\n|'+'---|'*len(df.columns)+'\n'+'\n'.join(
        '| '+' | '.join(map(str,row))+' |' for row in df.round(6).itertuples(index=False,name=None))


def generate(r,u,p):
    FIG.mkdir(exist_ok=True)
    val = pd.read_csv(REPORT/'model_comparison.csv').set_index('model').loc[r.model]
    winner = r.loc[r.ndcg_at_10.idxmax(),'model']
    def save(name,s):
        (OUT/(name+'.md')).write_text(s,encoding='utf8')
    save('final_model_comparison','# Full catalog ranking\n\nValidation selected popularity. Test leader '+winner+
         '. Deltas use the refitted popularity baseline. All models exclude combined history. '
         'Binary relevance starts at 4. Macro means use viewers with five prior and one positive held-out rating. '
         'Coverage divides distinct picks by 9,742. Latency includes evidence construction.\n\n'+
         table(r[['model','eligible_users','precision_at_10','recall_at_10','ndcg_at_10','delta','percent']])+
         '\n\n'+table(r[['model','unique_movies','catalog_coverage','mean_ms','median_ms','p95_ms','artifact_bytes']]))
    u['activity'] = pd.cut(u.history,[0,49,149,np.inf],labels=['Low','Medium','High'])
    group = u.groupby(['activity','model'],observed=True).agg(users=('userId','size'),ndcg=('ndcg_at_10','mean'),
        precision=('precision_at_10','mean'),recall=('recall_at_10','mean')).reset_index()
    group.to_csv(OUT/'user_group_analysis.csv',index=False)
    wide = u.pivot(index='userId',columns='model',values='ndcg_at_10')[r.model]
    stats = wide.agg(['mean','median','std']).T
    stats['hit_pct'] = wide.gt(0).mean()*100
    stats['zero_pct'] = 100-stats.hit_pct
    rng = np.random.default_rng(42)
    ix = rng.integers(len(wide),size=(5000,len(wide)))
    lines = []
    for a,b in itertools.combinations(wide.columns,2):
        diff = (wide[a]-wide[b]).to_numpy()
        lo,hi = np.quantile(diff[ix].mean(axis=1),[.025,.975])
        lines.append([a,b,diff.mean(),lo,hi])
    save('statistical_analysis','# User-level NDCG@10\n\n'+table(stats.reset_index())+
         '\n\nSample SD. Paired mean differences (A minus B), 95% percentile intervals from 5,000 user resamples, seed 42. '
         'Exploratory comparisons without multiplicity adjustment. Intervals condition on the fitted models.\n\n'+
         table(pd.DataFrame(lines,columns=['A','B','Difference','Lower','Upper']))+
         '\n\nActivity uses combined counts below 50, 50–149 and 150 or more.\n\n'+table(group))
    cf = wide.collaborative-wide.popularity
    movies = pd.read_csv(DATA/'movies_processed.csv').set_index('movieId')
    hist = u[u.model=='content'].set_index('userId')
    failure = [f'# Where lists miss\n\nCF leads popularity for {(cf>0).sum()} viewers, trails for {(cf<0).sum()} and ties for {(cf==0).sum()}. '
               f'All four miss for {wide.max(axis=1).eq(0).sum()} viewers. Popularity shows only {r.unique_movies.iloc[0]} distinct movies. '
               'Repeated exposure favors widely rated films. Content reaches more titles but identical genre vectors tie and ignore tone and plot. '
               'Short histories offer fewer preference signals. These are plausible mechanisms, not individual causal diagnoses.']
    for desc,subset in [('CF advantage',cf[cf>0]),('Popularity advantage',cf[cf<0]),('All miss',wide[wide.max(axis=1)==0])]:
        uid = hist.loc[subset.index].history.idxmin()
        picks = p[(p.userId==uid)&(p.model=='content')].iloc[0]
        m = movies.loc[picks.movieId]
        failure.append(f'## {desc} · viewer {uid}\n\n{hist.loc[uid,"history"]} prior ratings and {hist.loc[uid,"positives"]} positives. '
            f'Popularity NDCG {wide.loc[uid,"popularity"]:.4f}, CF {wide.loc[uid,"collaborative"]:.4f}. '
            f'First genre pick {m.title} ({m.genres}), hit flag {picks.hit}. Content hits {hist.loc[uid,"hits"]}/10.')
    save('failure_analysis','\n\n'.join(failure)+'\n\nTrue cold start is excluded. Unobserved relevance may reflect lack of exposure. A miss does not establish dislike.')
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
        'axes.titleweight':'bold','text.color':'#172443','axes.titlepad':16})
    labels = ['Popularity','Genre','Factors','Hybrid']
    colors = ['#008575','#7160be','#3473b5','#c76436']
    def start():
        return plt.subplots(figsize=(9,4.6))[1]
    def finish(ax,n,title,y):
        ax.set_title(title,loc='left')
        ax.set_ylabel(y)
        ax.grid(axis='y',alpha=.15)
        ax.set_axisbelow(True)
        if n.startswith('15'):
            ax.set(xlim=(0,1),ylim=(0,1))
        elif n.startswith('09'):
            ax.set(ylim=(0,1.03))
        elif n.startswith('06'):
            ax.set_ylim(-105,12)
        else:
            ax.margins(y=.21)
        for ext in ['png','svg']:
            ax.figure.savefig(FIG/(n+'.'+ext),dpi=300,bbox_inches='tight',pad_inches=.26)
        plt.close(ax.figure)
    def bars(name,title,y,values,x=labels,fmt='%.4f'):
        ax = start()
        b = ax.bar(x,values,color=colors,width=.61)
        ax.bar_label(b,fmt=fmt,padding=4)
        ax.axhline(0,color='#172443',linewidth=.8)
        finish(ax,name,title,y)
    def grouped(name,title,df,y):
        ax = start()
        df.plot.bar(ax=ax,color=colors,rot=0,width=.8)
        ax.legend(loc='lower left',bbox_to_anchor=(0,-.28),ncol=4,frameon=False)
        ax.set_xlabel('')
        for b in ax.containers:
            ax.bar_label(b,fmt='%.3f',fontsize=8,padding=3)
        finish(ax,name,title,y)
    metrics = ['precision_at_10','recall_at_10','ndcg_at_10']
    scores = r[metrics].copy()
    scores.index = labels
    scores.columns = ['Precision','Recall','NDCG']
    grouped('01_final_model_comparison','Test ranking quality at ten',scores,'Macro mean')
    for n,k,title in zip(['02_precision_at_10','03_recall_at_10','04_ndcg_at_10','05_catalog_coverage','06_improvement_over_popularity'],
            metrics+['catalog_coverage','percent'],['Precision@10','Recall@10','NDCG@10  /  Popularity leads','Catalog coverage','NDCG change from popularity']):
        bars(n,'Test  /  '+title,'Percent' if k=='percent' else 'Fraction',r[k])
    grouped('07_validation_vs_test_results','Validation and test have different eligible viewers',
        pd.DataFrame({'Validation':val.ndcg_at_10.values,'Test':r.ndcg_at_10.values},index=labels),'NDCG@10')
    g = group.pivot(index='activity',columns='model',values='ndcg')[r.model]
    g.columns = labels
    grouped('08_user_activity_performance','Test quality by prior rating count',g,'NDCG@10')
    ax = start()
    for k,c,l in zip(r.model,colors,labels):
        ax.step(np.sort(wide[k]),np.arange(1,len(wide)+1)/len(wide),label=l,color=c,where='post')
    ax.set_xlabel('NDCG@10')
    ax.legend()
    finish(ax,'09_per_user_ndcg_distribution','Test cumulative distribution  /  Factors and hybrid coincide','Share at or below score')
    times = r[['mean_ms','median_ms','p95_ms']].copy()
    times.index = labels
    grouped('10_recommendation_latency','Local test recommendation time',times,'Milliseconds')
    bars('11_model_size_comparison','Standalone refit files','MB',r.artifact_bytes/1e6,fmt='%.2f')
    conv = read(OUT/'conversation_evaluation.json')['summary']
    bars('12_conversation_success_rate','Offline HTTP scenarios','Scenarios',[conv['passed'],conv['failed']],['Pass','Fail'],'%d')
    total = len(pd.read_csv(DATA/'ratings_processed.csv',usecols=['movieId']))
    pct = total/(610*len(movies))*100
    bars('13_dataset_sparsity','MovieLens viewer and title pairs','Percent',[pct,100-pct],['Rated','Unknown'],'%.2f')
    counts = movies.genres.str.get_dummies('|').drop(columns=['(no genres listed)'],errors='ignore').sum().nlargest(10)
    ax = start()
    ax.bar_label(ax.bar(counts.index,counts,color=colors),padding=4)
    ax.tick_params(axis='x',rotation=35)
    finish(ax,'14_genre_distribution','Ten most frequent catalog genres','Titles')
    ax = start()
    ax.axis('off')
    for i,(label,value) in enumerate([('Eligible viewers',len(wide)),('Best test NDCG@10',f'{winner}   {r.ndcg_at_10.max():.5f}'),
                       ('Popularity hit rate',f'{stats.loc["popularity","hit_pct"]:.2f}%'),('Offline scenarios passed',str(conv['passed'])+' / '+str(conv['total']))]):
        ax.text(.03,.85-i*.23,label,fontsize=16)
        ax.text(.96,.85-i*.23,str(value),ha='right',fontsize=18,color=colors[i],weight='bold')
    finish(ax,'15_system_evaluation_summary','CineMind AI   /   Ranking and interaction checks','')

