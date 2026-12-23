# CineMind AI · Problem and method

Choosing a movie involves both a prediction problem and a conversation. A viewer may remember a film they enjoyed but need several turns to specify what would suit them today. CineMind AI investigates how far a reproducible offline recommender can support that decision with limited metadata.

The system uses 100,836 explicit ratings from 610 viewers and a catalog of 9,742 MovieLens titles. Equal timestamps stay together within each viewer’s history. Validation selected a popularity baseline over biased matrix factorization, genre cosine similarity and a weighted hybrid. The four methods were refitted on 91,061 earlier interactions before ranking the entire unseen catalog. A FastAPI service manages temporary preferences and feedback. A Streamlit interface presents explanations and supports anonymous discovery. Local language rules operate without external credentials.

Among 562 eligible test viewers, popularity achieved mean NDCG@10 of 0.049435, compared with 0.041844 for both factorization and the selected hybrid, and 0.006324 for genre similarity. The paired bootstrap interval for the advantage over factorization included zero. Genre similarity reached a wider range of movies. Twenty scripted offline conversations passed integrated application checks.

Sparse observations, a catalog ending in 2018 and the absence of real conversations limit interpretation. The benchmark measures recovery of recorded favorites. Future work should test whether the interactive controls improve discovery with real viewers.

A viewer who enjoyed Shutter Island may want another mystery, yet have no interest in horror tonight. A single historical score cannot express both conditions. CineMind AI separates a persistent historical signal from short-lived instructions that can be withdrawn during the conversation.

The engineering question is how to retrieve ten useful films while respecting explicitly stated constraints. The research question is whether learned viewer and movie representations beat a count of positive ratings under temporal evaluation. These questions require separate tests. A valid filter can still return a poor list.

# Architecture and evidence

The local parser identifies title references, genres, dates, exclusions and actions. The title resolver normalizes text and supports fuzzy matching. An ambiguous reference can trigger clarification instead of silently selecting an unrelated film.

An optional provider can return structured intent when rules do not suffice. Allowed actions and fields are validated. Local code owns catalog IDs, ranking and explanations. Provider failure can fall back to rules. Mocked failure tests cover integration behavior. No live provider quality or latency is claimed.

The session stores preferences, active filters, previous recommendation IDs and bounded dialogue. A reference such as the first one resolves against the displayed order before a replacement list is generated. Revision checks guard against stale updates. The default idle lifetime is 60 minutes and the history limit is 20 messages.

Seen and skipped movies are excluded. A dislike also subtracts 0.2 times the maximum genre cosine to disliked films from the normalized score. A like can change the positive seed profile. This temporary adjustment is separate from the frozen ranking experiment.

Every eligible viewer has five or more combined ratings and at least one test rating of four stars or higher. Each ranker orders the entire unseen catalog. No sampled negatives enter the comparison. The first ten titles define a list L and the held-out positives define a set R.

Resampling 562 viewer indices with replacement 5,000 times using seed 42 preserves pairing across methods. The 95% percentile interval for popularity minus factors is approximately [-0.000059, 0.015049]. It includes zero. The popularity minus genre interval is [0.032545, 0.053816]. These exploratory intervals condition on fixed fits and omit training variability.

All twenty passed offline. No invented titles, unsupported claims, hard-filter violations or cross-session leaks were detected. Mean turn latency was 7.614 ms and P95 was 10.620 ms. MovieLens contains no actual dialogues. Passing the scripts cannot establish satisfaction or robustness to all paraphrases.

The observed winner was a simple count of positive ratings. Its limited coverage and many zero-hit histories leave substantial room for improvement. The practical contribution is a reproducible comparison paired with a working way for viewers to correct the system during a session.
