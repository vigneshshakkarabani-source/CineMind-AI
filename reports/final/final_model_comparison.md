# Full catalog ranking

Validation selected popularity. Test leader popularity. Deltas use the refitted popularity baseline. All models exclude combined history. Binary relevance starts at 4. Macro means use viewers with five prior and one positive held-out rating. Coverage divides distinct picks by 9,742. Latency includes evidence construction.

| model | eligible_users | precision_at_10 | recall_at_10 | ndcg_at_10 | delta | percent |
|---|---|---|---|---|---|---|
| popularity | 562 | 0.031139 | 0.047006 | 0.049435 | 0.0 | 0.0 |
| content | 562 | 0.003915 | 0.007439 | 0.006324 | -0.043111 | -87.208086 |
| collaborative | 562 | 0.027758 | 0.041816 | 0.041844 | -0.007591 | -15.356109 |
| hybrid | 562 | 0.027758 | 0.041816 | 0.041844 | -0.007591 | -15.356109 |

| model | unique_movies | catalog_coverage | mean_ms | median_ms | p95_ms | artifact_bytes |
|---|---|---|---|---|---|---|
| popularity | 101 | 0.010367 | 0.838494 | 0.69515 | 1.4589 | 1756288 |
| content | 808 | 0.08294 | 1.908041 | 1.45735 | 3.82082 | 4274117 |
| collaborative | 83 | 0.00852 | 1.588104 | 1.38695 | 2.424525 | 5209191 |
| hybrid | 83 | 0.00852 | 4.614182 | 4.01535 | 6.94959 | 10183527 |