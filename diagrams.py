"""Editable diagrams. Each row is a directed path."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams['svg.fonttype']='none'
out = Path('docs/diagrams')
out.mkdir(parents=True,exist_ok=True)
graphs = [
('System architecture','MovieLens|Final training|Saved models|FastAPI startup','Streamlit|FastAPI|ConversationManager|SessionReranker','Ranked films|API response|Streamlit|Viewer'),
('Learning pipeline','Train|Fit four rankers|Validation NDCG|Freeze settings','Train + validation|Fixed refit|Test once|Saved metrics'),
('Preprocessing','GroupLens ZIP|Four CSV files|Schema audit|UTC events','UTC events|Time groups|Temporal split|Fit history','Movies|Title year|Genre indicators|Catalog features'),
('Hybrid ranking','Unseen titles|Factor scores|Percentile ranks|CF component','Unseen titles|Genre cosine|Percentile ranks|Genre component','Both components|Weighted sum|Stable top ten|Evidence'),
('Conversation','Message|Rules|Resolved intent|State update','Unresolved text|Optional LLM|Validated intent|State update','Updated state|Hard filters|Ranker|Explanation'),
('Feedback','Displayed ID|Seen or skip|Exclude ID|Refresh list','Displayed ID|Like|Genre profile|Refresh list','Displayed ID|Dislike|Penalty + exclusion|Refresh list'),
('API sequence','Browser|Streamlit|FastAPI|Manager'),
('Deployment','Browser|Port 8501|Streamlit|backend:8000','Read-only mounts|FastAPI startup|One worker|Local sessions'),
('Data flow','Raw ratings|Time split|Fit events|Profiles','Catalog|Genre features|Model bundle|Local scoring','Test holdout|One-time scorer|Sealed CSVs|Analytics'),
('Session state','Create|Active|Validated update|Active','Active|Reset|Cleared state|Active','Active|Idle timeout|Expired|New session')]
for n,(name,*rows) in enumerate(graphs,1):
    fig,ax = plt.subplots(figsize=(13,4.8),facecolor='#11182c')
    ax.axis('off')
    ax.set(xlim=(0,12),ylim=(0,4.4))
    ax.text(.15,4.04,f'{n:02}    /    {name}',fontsize=21,weight='bold',color='#ecedff')
    for j,path in enumerate(rows):
        y = 3.05-j*1.16
        for k,label in enumerate(path.split('|')):
            x = .07+3*k
            ax.add_patch(FancyBboxPatch((x,y-.36),2.55,.72,boxstyle='round,pad=.04,rounding_size=.13',
                         facecolor=['#25355a','#343765','#17555d','#483e72'][k],edgecolor='#7787b7'))
            ax.text(x+1.275,y,label,color='white',fontsize=12.5,ha='center',va='center')
            if n!=7 and k:
                ax.annotate('',(x-.03,y),(x-.44,y),arrowprops=dict(arrowstyle='->',color='#72ebd7',lw=2))
    if n==7:
        for k in range(4):
            ax.plot([1.35+k*3]*2,[.1,2.65],ls='--',color='#7787b7')
        for j,label in enumerate(['Prompt','POST /chat','Update + rank','List and state','Validated JSON','Render cards']):
            i = min(j,5-j)
            x,y = 1.35+i*3,2.37-j*.43
            ax.annotate('',(x+3,y) if j<3 else (x,y),(x,y) if j<3 else (x+3,y),
                        arrowprops=dict(arrowstyle='->',color='#72ebd7',lw=2))
            ax.text(x+1.5,y+.07,label,ha='center',color='white',fontsize=11)
    for ext in ('png','svg'):
        fig.savefig(out/(f'{n:02}_'+name.lower().replace(' ','_')+'.'+ext),dpi=200,bbox_inches='tight')
    plt.close(fig)

