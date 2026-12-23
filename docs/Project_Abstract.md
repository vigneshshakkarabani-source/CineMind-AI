# CineMind AI

Choosing a movie involves both a prediction problem and a conversation. A viewer may remember a film they enjoyed but need several turns to specify what would suit them today. CineMind AI investigates how far a reproducible offline recommender can support that decision with limited metadata.

The system uses 100,836 explicit ratings from 610 viewers and a catalog of 9,742 MovieLens titles. Equal timestamps stay together within each viewer’s history. Validation selected a popularity baseline over biased matrix factorization, genre cosine similarity and a weighted hybrid. The four methods were refitted on 91,061 earlier interactions before ranking the entire unseen catalog. A FastAPI service manages temporary preferences and feedback. A Streamlit interface presents explanations and supports anonymous discovery. Local language rules operate without external credentials.

Among 562 eligible test viewers, popularity achieved mean NDCG@10 of 0.049435, compared with 0.041844 for both factorization and the selected hybrid, and 0.006324 for genre similarity. The paired bootstrap interval for the advantage over factorization included zero. Genre similarity reached a wider range of movies. Twenty scripted offline conversations passed integrated application checks.

Sparse observations, a catalog ending in 2018 and the absence of real conversations limit interpretation. The benchmark measures recovery of recorded favorites. Future work should test whether the interactive controls improve discovery with real viewers.
