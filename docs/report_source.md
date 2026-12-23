# Introduction|s01
A viewer who enjoyed Shutter Island may want another mystery, yet have no interest in horror tonight. A single historical score cannot express both conditions. CineMind AI separates a persistent historical signal from short-lived instructions that can be withdrawn during the conversation.
Problem statement and motivation
The engineering question is how to retrieve ten useful films while respecting explicitly stated constraints. The research question is whether learned viewer and movie representations beat a count of positive ratings under temporal evaluation. These questions require separate tests. A valid filter can still return a poor list.
# Project objectives and scope|d01
Compare four methods on identical candidates, preserve a final holdout and expose the result through a local application. Returning viewers should avoid previously rated films. Anonymous viewers should be able to begin with a familiar title. A rejected film should leave the current list immediately.
The scope covers historical discovery and offline instruction following. Access to streaming services, current theatrical releases and persistent personal accounts would require other data and infrastructure. No live provider is needed for the demonstrated path.
# Literature review
Harper and Konstan [1] describe the provenance and development of MovieLens. Ratings arise from viewer activity on a recommendation platform. An absent rating may indicate an unseen film, a decision to skip rating it or a title that was unavailable at the time. The experiment therefore never adds artificial zero-star training examples.
Koren, Bell and Volinsky [2] describe latent factor models for recommendation. A low-dimensional representation lets observations for one film inform estimates for another. Bias terms model rating tendencies that need not be taste signals. This project evaluates the order induced by those estimates, even though optimization targets observed score error.
Järvelin and Kekäläinen [3] describe discounted cumulative gain for ranked retrieval. A relevant first result is worth more than the same result near the end. Normalizing by the ideal list allows comparisons between viewers with different numbers of relevant movies. This implementation reduces relevance to a binary label for consistency across methods.
# Existing approaches and proposed system|d04
Popularity pools evidence across viewers but can repeat the same titles. Content methods can represent a new movie from its genres. Collaborative methods can learn associations absent from genre labels, provided that enough overlapping ratings exist.
A hybrid can combine those strengths, but the weighting is empirical. Both endpoints were eligible. The selected endpoint gives the genre branch no influence in the benchmark. In the interactive application an explicit favorite can independently activate content scoring.
# System requirements and technology stack|d08
The tested environment used Python 3.11.15 on Windows with eight logical processors and 7.31 GiB visible RAM. This describes the measurement machine, not a minimum requirement. A browser and two free loopback ports are needed. Network access is required for initial installation and data acquisition.
NumPy implements factor updates and vector scoring. pandas handles partition and catalog joins. Scikit-learn encodes genre sets. Joblib persists trusted bundles. Pydantic validates the HTTP boundary. FastAPI owns the models and Streamlit renders the interface. Plotly supplies interactive plots and Matplotlib exports fixed exhibits.
# Dataset description|f13
The small GroupLens snapshot [1] provides 610 anonymized viewer IDs, 9,742 catalog titles and 100,836 ratings. Only 9,724 titles have observed scores. The remaining 18 stay eligible in the full catalog.
There are 3,683 tag events and 9,742 link rows. Eight optional TMDb values are missing. IMDb identifiers are read as strings so leading zeros survive. Links and tags are excluded from training. Tag timestamps would need their own availability rules before use.
# Data preprocessing and integrity|d03
The loader preserves the original ZIP and reads four expected files. Validation checks column identity, rating increments, timestamps, repeated user and movie pairs and references to the movie catalog. The raw rating range is 0.5 through 5.0. Event timestamps are converted from Unix seconds to UTC.
A year is extracted only from a final parenthesized four-digit suffix. Missing years stay unknown. Genre labels are split at the pipe delimiter and the no-genres marker contributes no feature. A movie can count in several genre totals.
# Exploratory data analysis|f14
Drama and comedy dominate the genre counts. Even a perfect genre match can leave hundreds of plausible titles. This makes a deterministic tie rule important. It also suggests that a genre signal may be more useful as a viewer-controlled constraint than as a complete retrieval method.
The full matrix contains 5,942,620 possible viewer and title pairs. Approximately 98.30% have no rating. The exploratory stage used the complete snapshot for descriptive summaries. This is distinct from fitting rating-derived features, which uses earlier partitions only.
# Feature engineering and chronology|d02
Sort each viewer’s distinct timestamp groups. For n groups, use floor(0.8n) and floor(0.9n) as cumulative boundaries. Earlier experiments used 81,493 training and 9,568 validation rows. The remaining 9,775 ratings form the final holdout.
For viewers 99, 163, 191, 429 and 547 the boundaries coincide. Their last groups contain 58 events in total. Moving them into validation would reproduce the planned totals but change the experiment. Exact row equality and strict chronological separation were verified instead.
During refit, counts, means, positive histories, preferred genres, biases and factors were rebuilt from the 91,061 earlier rows. Per-viewer cutoffs allow other viewers’ later activity. This is not a global calendar simulation.
# Popularity-based recommendation|f05
For movie i the score is the sum over observed ratings of the indicator that r_ui is at least four. Candidates exclude any film already rated by the viewer, even if the earlier rating was poor. Unrated titles remain candidates. Equal counts favor ascending MovieLens ID.
Popularity led the validation comparison and is the returning-viewer default. It also supplies a fallback when there is no usable content profile. On test it reached only 101 distinct films. A high rank for widely rated titles can reflect exposure as well as preference.
# Collaborative filtering and matrix factorization|f07
The predicted rating is global mean + viewer bias + film bias + p_u dot q_i. Each vector contains 50 learned values. The objective sums squared errors on observed pairs with L2 penalties on biases and factor norms. The error is the rating minus the current estimate.
For each shuffled batch the viewer update adds learning rate times (error times movie vector minus regularization times viewer vector). Movie updates use the corresponding original viewer vectors. Repeated indices accumulate contributions. Batches contain 128 events.
Eight trials crossed 20 or 50 factors, steps 0.005 or 0.01 and penalties 0.02 or 0.05. The selected step was 0.005 and penalty 0.05. Final training used seed 42 and stopped after exactly five epochs without consulting test performance.
# Content filtering and cosine similarity|s02
Each title is represented by binary genre membership. The profile is the mean vector of distinct positively rated movies. A viewer who likes both a comedy and a comedy-drama has more weight on comedy than drama.
Cosine similarity equals the dot product divided by the product of vector lengths. This compares direction independently of profile magnitude. A zero profile falls back to popularity. Explicit seeds and requested genres allow a usable direction before a new viewer has any ratings.
# Hybrid recommendation|f06
Within the common candidate set, convert both score arrays to percentile ranks. The blended score is alpha times collaborative percentile plus (1 minus alpha) times content percentile. Averaging tied ranks avoids creating arbitrary differences before combination.
Five validation weights from zero through one were evaluated at quarter intervals. The best interior value was 0.75 with NDCG 0.029622. The endpoint at one scored 0.047162. It reproduces the factor ranking and incurs extra computation. Neither the weight nor the deployment selection changed after testing.
# Conversational AI and LLM integration|d05
The local parser identifies title references, genres, dates, exclusions and actions. The title resolver normalizes text and supports fuzzy matching. An ambiguous reference can trigger clarification instead of silently selecting an unrelated film.
An optional provider can return structured intent when rules do not suffice. Allowed actions and fields are validated. Local code owns catalog IDs, ranking and explanations. Provider failure can fall back to rules. Mocked failure tests cover integration behavior. No live provider quality or latency is claimed.
# Session memory and feedback|d06
The session stores preferences, active filters, previous recommendation IDs and bounded dialogue. A reference such as the first one resolves against the displayed order before a replacement list is generated. Revision checks guard against stale updates. The default idle lifetime is 60 minutes and the history limit is 20 messages.
Seen and skipped movies are excluded. A dislike also subtracts 0.2 times the maximum genre cosine to disliked films from the normalized score. A like can change the positive seed profile. This temporary adjustment is separate from the frozen ranking experiment.
# Explainable recommendations|s08
A reason accompanies each card. The evidence may include a positive count, matching genres, a release-year restriction or similarity to a favorite. The Why action retrieves the explanation for the selected movie. A genre overlap does not imply shared actors, plot or language.
When cast, runtime or platform availability is unknown, the system should say so. This limitation is especially relevant in conversational systems because fluent text can make an unsupported assertion appear reliable.
# System architecture and API design|d07
The Streamlit process uses a server-side HTTP client. FastAPI loads the final bundle during lifespan startup. Catalog statistics and analytical reports are prepared once. Ranking requests run without fitting. A health endpoint exposes readiness and the active provider.
The browser does not receive API keys. Request validation rejects conflicting or malformed values. Error responses include a request identifier. Session data lives inside one worker, so a restart deliberately loses temporary state. Read-only endpoints can be retried without replaying feedback actions.
# Implementation and user interface|s06
Home supports profile selection. Discover searches titles and narrows results. My Recommendations accepts favorite films, genre preferences and ranking choices. My Favorites displays positive feedback. The assistant carries forward active restrictions. Analytics separates development measurements from the held-out comparison. About documents the snapshot and scope.
For the demonstration, enter “I liked Shutter Island.” Follow with “Only movies from 2000 onward.” Then enter “Skip horror.” Removing Horror later should preserve the year. The visible chips allow viewers to verify that behavior.
# Evaluation metrics|d09
Every eligible viewer has five or more combined ratings and at least one test rating of four stars or higher. Each ranker orders the entire unseen catalog. No sampled negatives enter the comparison. The first ten titles define a list L and the held-out positives define a set R.
Precision is the size of the intersection divided by ten. Recall divides that intersection by the size of R. DCG sums the binary hit at rank j divided by log base two of j plus one. Ideal DCG places min(10, size of R) hits first. NDCG divides DCG by this ideal.
Macro means weight each viewer equally. Catalog coverage divides the union of all recommended IDs by 9,742. These measures address different questions. A diverse list can still miss every recorded positive.
# Experimental results|f01
Table 1. Full-catalog test results across 562 eligible viewers
TABLE
Validation included 543 viewers. The two stages differ in histories and eligibility. Popularity led both, with validation NDCG 0.059236 and test NDCG 0.049435. The factor and hybrid methods each trailed the refitted baseline by 0.007591, or 15.36%. Genre cosine trailed by 87.21%.
# Statistical analysis|f09
The popularity mean masks a median of zero and sample standard deviation of 0.118467. Only 20.64% of viewers had a hit. Corresponding hit rates were 18.86% for factors and hybrid and 3.56% for genre cosine.
Resampling 562 viewer indices with replacement 5,000 times using seed 42 preserves pairing across methods. The 95% percentile interval for popularity minus factors is approximately [-0.000059, 0.015049]. It includes zero. The popularity minus genre interval is [0.032545, 0.053816]. These exploratory intervals condition on fixed fits and omit training variability.
# Activity and failure cases|f08
Low activity means fewer than 50 prior ratings, medium means 50 through 149 and high means at least 150. Group sizes are 220, 187 and 155. Popularity mean NDCG is 0.0482, 0.0378 and 0.0652 respectively. These are descriptive groups, not causal effects of rating more films.
Viewer 549 had 18 ratings and three test positives. Factors achieved 0.1413 while popularity missed. Viewer 278 also had 18 ratings. Popularity achieved 0.2044 and factors missed. Viewer 544 had twelve prior ratings and ten positives. All four lists missed, including the genre list led by GoldenEye. A missing hit is not a recorded dislike.
# Conversation evaluation|f12
Twenty scripted conversations cover four cases each of cold start, follow-up, conflicting constraints, feedback and unsupported metadata. The HTTP harness checks expected states, returned IDs, filter compliance, evidence and an independent sentinel session across 34 turns.
All twenty passed offline. No invented titles, unsupported claims, hard-filter violations or cross-session leaks were detected. Mean turn latency was 7.614 ms and P95 was 10.620 ms. MovieLens contains no actual dialogues. Passing the scripts cannot establish satisfaction or robustness to all paraphrases.
# Testing and performance|f10
The clean Python 3.11 environment passed 115 tests. Browser checks exercised profile changes, filters, movie search, feedback, explanations and reset. The service restarted successfully. One dependency emits an AnyIO deprecation warning.
Local startup took 9.329 seconds including readiness polling. Standalone loading took 1.144 seconds. Worker tree RSS was 293.4 MiB. Twenty warm requests per endpoint yielded means of 15.839 ms for recommendations and 13.974 ms for rule-based chat. Browser rendering and remote inference were excluded. The chart measures only model calls.
# Deployment and limitations|d10
Run the launcher on loopback after preparing the data and refits. Separate Docker definitions isolate the UI and API, with read-only mounts for inputs. Compose syntax was inspected but Docker execution was unavailable. No public service was provisioned.
The worker bounds POST bodies and can apply an address quota. Hosted use requires authentication, TLS and shared session storage. Model files must come from trusted training runs. Demo profiles are examples rather than authenticated accounts.
# Future enhancements and conclusion|f15
A stronger evaluation would include calendar-aware catalog availability, larger temporal cohorts and controlled trials of viewer satisfaction. A study could randomize the presence of explanations and measure whether viewers reach a satisfactory choice faster. Metadata enrichment would require separate provenance and coverage checks.
The observed winner was a simple count of positive ratings. Its limited coverage and many zero-hit histories leave substantial room for improvement. The practical contribution is a reproducible comparison paired with a working way for viewers to correct the system during a session.
# References and appendices
[1] Harper, F. Maxwell, and Joseph A. Konstan. The MovieLens Datasets: History and Context. ACM Transactions on Interactive Intelligent Systems, 2015. https://doi.org/10.1145/2827872
[2] Koren, Yehuda, Robert Bell and Chris Volinsky. Matrix Factorization Techniques for Recommender Systems. Computer 42(8), 30–37, 2009. https://doi.org/10.1109/MC.2009.263
[3] Järvelin, Kalervo and Jaana Kekäläinen. Cumulated Gain-Based Evaluation of IR Techniques. ACM Transactions on Information Systems 20(4), 422–446, 2002. https://doi.org/10.1145/582415.582418
Appendix A. Reproduction
Install the locked environment. Run python -m src.audit, python prepare_release.py and python run_app.py. See the source README for testing. The GroupLens license remains in the original archive. Personal submission details must be completed by the author.
Appendix B. Evidence
The config folder contains the frozen model and evaluation files. Under reports/final the evaluation manifest binds the test summaries, predictions and viewer metrics. The statistical analysis gives all paired comparisons. The conversational JSON gives expected and observed states. Reuse these outputs for reporting.
