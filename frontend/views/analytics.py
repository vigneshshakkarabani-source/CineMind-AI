import pandas as pd
import plotly.express as px
import streamlit as st
from frontend.components.state import S
from frontend.components.art import stats


def chart(title,values,x,y,kind="bar",key=None):
    if values.empty or x not in values or y not in values:
        st.info(title+" unavailable")
        return
    colors = ["#a788ff","#54d4d1","#f8af82","#8489ea"]
    if kind=="line":
        fig = px.line(values,x=x,y=y,markers=True,color_discrete_sequence=colors)
    else:
        fig = px.bar(values,x=x,y=y,color=x if x=="model" else None,
                     text_auto=".4f" if x=="model" else False,color_discrete_sequence=colors)
    fig.update_layout(title=dict(text=title,x=.04,xanchor="left",font_size=14),
                      height=410 if x=="genre" else 335,showlegend=False,
                      margin=dict(l=66,r=28,t=58,b=98 if x=="genre" else 76),
                      paper_bgcolor="#141a2b",plot_bgcolor="#141a2b",font_color="#e9ebff")
    fig.update_yaxes(rangemode="tozero",automargin=True,title=None,gridcolor="#303950")
    fig.update_xaxes(automargin=True,title=None,tickangle=-55 if x=="genre" else -25 if x=="model" else 0)
    if x=="model":
        fig.update_traces(textposition="auto",textfont_size=11)
    st.plotly_chart(fig,width="stretch",key=key or title,theme=None,config={"displayModeBar":False})


def render():
    st.title("Model Analytics")
    a = S.analytics
    d,t = a["dataset"],a["training"]
    stats(d)
    st.caption(f"Full historical snapshot. {1-d['ratings']/(d['movies']*d['users']):.2%} of viewer and movie pairs have no rating. Missing ratings are unknown.")
    if a.get("final"):
        st.subheader("Final test results")
        test = pd.DataFrame(a["final"])
        st.caption(f"{int(test.eligible_users.iloc[0])} eligible viewers · {t['ratings']:,} refit ratings · Auto uses {a['selected']} unless preferences guide the ranking.")
        st.dataframe(test[["model","ndcg_at_10","precision_at_10","recall_at_10","catalog_coverage"]].sort_values("ndcg_at_10",ascending=False),hide_index=True,width="stretch")
    st.subheader("Catalog and training activity")
    genres = pd.DataFrame(d["genres"].items(),columns=["genre","titles"])
    chart("Genre distribution across the catalog",genres.sort_values("titles",ascending=False),"genre","titles")
    left,right = st.columns(2)
    with left:
        dist = pd.DataFrame([(float(k),v) for k,v in t["distribution"].items()],columns=["stars","events"])
        chart("Training ratings",dist,"stars","events")
    with right:
        counts = pd.DataFrame([(int(k),v) for k,v in t["popularity"].items()],columns=["votes","films"])
        counts["range"] = pd.cut(counts.votes,[-1,0,4,9,24,49,99,100000],labels=["0","1-4","5-9","10-24","25-49","50-99","100+"])
        chart("Training popularity",counts.groupby("range",observed=True).films.sum().reset_index(),"range","films")
    st.subheader("VALIDATION RESULTS")
    st.success("Best validation NDCG@10: "+a["selected"].title())
    df = pd.DataFrame(a["validation"])
    if df.empty:
        st.warning("Model comparison unavailable.")
    else:
        st.dataframe(df,width="stretch",hide_index=True)
        st.caption("Relative NDCG changes in the table are percentages against popularity. Negative values indicate a decline.")
        for i,(field,label) in enumerate([("precision_at_10","Precision@10"),("recall_at_10","Recall@10"),
                ("ndcg_at_10","NDCG@10"),("catalog_coverage","Catalog coverage"),("average_inference_ms","Mean inference time (ms)")]):
            if not i%2:
                cols = st.columns(2)
            with cols[i%2]:
                chart(label,df,"model",field)
        with cols[1]:
            chart("Hybrid weight vs NDCG@10",pd.DataFrame(a["weights"]),"alpha","ndcg_at_10","line")
    st.write("Precision measures relevant hits per ten suggestions. Recall measures the share of held-out positives retrieved. NDCG rewards placing those hits early. Coverage is the fraction of titles shown across viewers.")
    st.write("Cold start occurs when a viewer or film has little history. Genre preferences and population counts help fill the gap.")
    with st.expander("Validation-selected configuration"):
        st.json(a["configuration"])
