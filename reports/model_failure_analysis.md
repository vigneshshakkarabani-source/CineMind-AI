# Observed validation failure cases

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