# Validation comparison

popularity wins at 0.059236 validation NDCG@10, +0.00% relative to popularity. Select the standalone model when a fusion endpoint ties it.

Fit on observed training ratings only. Rank all unseen titles for viewers with five training ratings and at least one validation positive (four stars or higher). Average top-ten metrics per user. The strict floor split leaves five histories without validation events. See [split details](data_split_report.md). Timings measure one local pass including evidence generation. Training times cover the selected trial including checkpoints, content construction or fusion tuning with fitted inputs. Sizes count serialized models in decimal MB.

|model|precision_at_10|recall_at_10|ndcg_at_10|eligible_users|catalog_coverage|average_inference_ms|median_inference_ms|p95_inference_ms|fallback_users|split|training_time_seconds|model_size_mb|absolute_ndcg_improvement|relative_ndcg_improvement_percent|validation_rmse|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|popularity|0.035543|0.059261|0.059236|543|0.009238|0.580841|0.472200|1.160450|0|validation|0.076320|0.848837|0.000000|0.000000|-|
|collaborative|0.030571|0.046686|0.047162|543|0.007596|1.280291|1.168500|1.860990|0|validation|5.250188|4.892513|-0.012074|-20.383302|1.175205|
|content|0.003867|0.009823|0.007536|543|0.082529|1.572530|1.286800|3.239370|1|validation|0.117718|4.228440|-0.051700|-87.277901|-|
|hybrid|0.030571|0.046686|0.047162|543|0.007596|4.135444|3.751100|6.355460|0|validation|8.019295|10.008470|-0.012074|-20.383302|-|