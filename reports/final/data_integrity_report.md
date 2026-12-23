# Integrity

Users, movies, rated movies, ratings, tags and links respectively [610, 9742, 9724, 100836, 3683, 9742]. Exact raw event equality, unique pairs, intact time groups and strict ordering passed.

# Chronological split of 100,836 ratings

Per user, sort distinct times and floor the 80% and 90% cumulative group boundaries. Ties stay together, so row shares vary. Strict chronology, exact record conservation and unique pairs verified. Test is reserved for Phase 6.

- train 81,493 rows (reference 81,493, difference +0)
- validation 9,568 rows (reference 9,626, difference -58)
- test 9,775 rows (reference 9,717, difference +58)

Equal cutoffs leave 5 validation histories empty. Final group sizes by user are {99: 8, 163: 9, 191: 34, 429: 1, 547: 6}, totaling 58 rows. A minimum of one validation group for each such viewer would explain the planned counts but would change the floor rule. No rows were reassigned. This changes who can qualify and therefore the metric averages. The reference implementation was unavailable, so its policy is unconfirmed.

The original reservation ended at final scoring. Refit uses 91,061 rows, 58 below plan.