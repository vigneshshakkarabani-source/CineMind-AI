# Phase 3 summary

popularity wins at 0.059236 validation NDCG@10, +0.00% relative to popularity. Select the standalone model when a fusion endpoint ties it.

Fit on observed training ratings only. Rank all unseen titles for viewers with five training ratings and at least one validation positive (four stars or higher). Average top-ten metrics per user. The strict floor split leaves five histories without validation events. See [split details](data_split_report.md). Timings measure one local pass including evidence generation. Training times cover the selected trial including checkpoints, content construction or fusion tuning with fitted inputs. Sizes count serialized models in decimal MB.

Compare positive counts, biased matrix factorization, mean liked-genre cosine and weighted average percentile ranks.

|model|precision_at_10|recall_at_10|ndcg_at_10|eligible_users|catalog_coverage|average_inference_ms|median_inference_ms|p95_inference_ms|fallback_users|split|training_time_seconds|model_size_mb|absolute_ndcg_improvement|relative_ndcg_improvement_percent|validation_rmse|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|popularity|0.035543|0.059261|0.059236|543|0.009238|0.580841|0.472200|1.160450|0|validation|0.076320|0.848837|0.000000|0.000000|-|
|collaborative|0.030571|0.046686|0.047162|543|0.007596|1.280291|1.168500|1.860990|0|validation|5.250188|4.892513|-0.012074|-20.383302|1.175205|
|content|0.003867|0.009823|0.007536|543|0.082529|1.572530|1.286800|3.239370|1|validation|0.117718|4.228440|-0.051700|-87.277901|-|
|hybrid|0.030571|0.046686|0.047162|543|0.007596|4.135444|3.751100|6.355460|0|validation|8.019295|10.008470|-0.012074|-20.383302|-|

## Collaborative search

|latent_factors|learning_rate|regularization|maximum_epochs|evaluation_interval|patience|seed|epoch|training_loss|precision_at_10|recall_at_10|ndcg_at_10|eligible_users|catalog_coverage|rmse|best_epoch|training_time_seconds|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|20|0.005000|0.020000|50|5|3|42|5|0.743389|0.030203|0.042726|0.045398|543|0.007185|1.173688|5|3.398252|
|20|0.005000|0.050000|50|5|3|42|5|0.745324|0.029466|0.042515|0.044558|543|0.007185|1.174390|5|2.889435|
|20|0.010000|0.020000|50|5|3|42|5|0.704630|0.024494|0.030967|0.034521|543|0.006262|1.165325|5|2.852119|
|20|0.010000|0.050000|50|5|3|42|5|0.708783|0.024125|0.030773|0.034473|543|0.006262|1.165996|5|3.097482|
|50|0.005000|0.020000|50|5|3|42|5|0.738486|0.030755|0.046711|0.047033|543|0.007493|1.174470|5|5.555651|
|50|0.005000|0.050000|50|5|3|42|5|0.741489|0.030571|0.046686|0.047162|543|0.007596|1.175205|5|5.250188|
|50|0.010000|0.020000|50|5|3|42|5|0.693553|0.027624|0.039638|0.041453|543|0.006569|1.166080|5|4.958961|
|50|0.010000|0.050000|50|5|3|42|5|0.701786|0.027072|0.039157|0.040839|543|0.006159|1.166851|5|5.091373|

## Rank fusion

|alpha|precision_at_10|recall_at_10|ndcg_at_10|eligible_users|catalog_coverage|
|---|---|---|---|---|---|
|0.000000|0.003867|0.009823|0.007536|543|0.082529|
|0.250000|0.012155|0.022802|0.022169|543|0.046910|
|0.500000|0.014917|0.027295|0.025860|543|0.037877|
|0.750000|0.018232|0.031951|0.029622|543|0.028126|
|1.000000|0.030571|0.046686|0.047162|543|0.007596|

## Most active

Input `{'user_id': 414}`. Training history 2300. Selected popularity. Highest validation NDCG@10 for returning users. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|58559|Dark Knight, The (2008)|Action, Crime, Drama, IMAX|97.000000|97 training viewers rated this film at least four stars.|
|2|79132|Inception (2010)|Action, Crime, Drama, IMAX, Mystery, Sci-Fi, Thriller|92.000000|92 training viewers rated this film at least four stars.|
|3|1258|Shining, The (1980)|Horror|63.000000|63 training viewers rated this film at least four stars.|
|4|60069|WALL·E (2008)|Adventure, Animation, Children, Romance, Sci-Fi|59.000000|59 training viewers rated this film at least four stars.|
|5|2324|Life Is Beautiful (La Vita è bella) (1997)|Comedy, Drama, Romance, War|58.000000|58 training viewers rated this film at least four stars.|
|6|68157|Inglourious Basterds (2009)|Action, Drama, War|57.000000|57 training viewers rated this film at least four stars.|
|7|68954|Up (2009)|Adventure, Animation, Children, Drama|56.000000|56 training viewers rated this film at least four stars.|
|8|1219|Psycho (1960)|Crime, Horror|55.000000|55 training viewers rated this film at least four stars.|
|9|8368|Harry Potter and the Prisoner of Azkaban (2004)|Adventure, Fantasy, IMAX|54.000000|54 training viewers rated this film at least four stars.|
|10|1203|12 Angry Men (1957)|Drama|43.000000|43 training viewers rated this film at least four stars.|

## Observed validation failure cases

## Collaborative loss against popularity

User 375 has 26 training events and 1 validation positives. Sample relevant IDs [356].

- content NDCG@10 0.000000, hits [], first pick Stunt Man, The (1980)
- collaborative NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)
- hybrid NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)
- popularity NDCG@10 0.630930, hits [356], first pick Shawshank Redemption, The (1994)

## Widest remaining model disagreement

User 106 has 26 training events and 1 validation positives. Sample relevant IDs [86880].

- content NDCG@10 1.000000, hits [86880], first pick Pirates of the Caribbean: On Stranger Tides (2011)
- collaborative NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)
- hybrid NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)
- popularity NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)

## Short history and zero content hits

User 544 has 10 training events and 1 validation positives. Sample relevant IDs [694].

- content NDCG@10 0.000000, hits [], first pick GoldenEye (1995)
- collaborative NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)
- hybrid NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)
- popularity NDCG@10 0.000000, hits [], first pick Shawshank Redemption, The (1994)

A global hit can outrank a viewer's actual interests, and fitted rating estimates can also miss popular choices. Short histories supply few positive examples. Genres cannot distinguish films with identical vectors. These examples show ranking misses, not proof of dislike or of a causal mechanism.

## Limits and handoff

Validation guided tuning, so these scores are not final generalization estimates. Per-user cutoffs differ in calendar time. Exposure bias, sparse feedback and identical genre vectors limit discovery. The offline engine accepts temporary preferences for Phase 4. Keep the selected settings fixed for Phase 6. No test performance was measured.