# Evidence and limits

Phase 2 explored the full historical data and verified partitions, so the test file cannot be described as never accessed. Structural checks compare rows without computing test relevance. Phase 3 inputs in model_utils.load_inputs are train, validation and static movie metadata. Base.fit builds history and counts from its supplied training rows. Genre features use catalog metadata and positive training seeds. Validation determines checkpoints, parameters and strategy. No evidence in the experiment tables, model code or reports of test-based tuning, fixed recommendation lists or test profile construction. Logs cannot establish every historical action.

The final trainer combines only train and validation. Full catalog availability and different calendar cutoffs per viewer can expose later movies or other users' later behavior. This evaluates per-user continuation, not a global time simulation. No causal or live satisfaction inference.
