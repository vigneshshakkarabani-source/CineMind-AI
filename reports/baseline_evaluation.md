# Popularity baseline

Per user, sort distinct times and floor the 80% and 90% cumulative group boundaries. Ties stay together, so row shares vary. Strict chronology, exact record conservation and unique pairs verified. Test is reserved for Phase 6.

- train 81,493 rows (reference 81,493, difference +0)
- validation 9,568 rows (reference 9,626, difference -58)
- test 9,775 rows (reference 9,717, difference +58)

Equal cutoffs leave 5 validation histories empty. Final group sizes by user are {99: 8, 163: 9, 191: 34, 429: 1, 547: 6}, totaling 58 rows. A minimum of one validation group for each such viewer would explain the planned counts but would change the floor rule. No rows were reassigned. This changes who can qualify and therefore the metric averages. The reference implementation was unavailable, so its policy is unconfirmed.


Rank every catalog film by training votes of at least four stars, then ascending ID. Skip seen titles. No negative sampling. Average per-user metrics for viewers with five or more training events and at least one positive validation event. NDCG@10 is primary.

|Metric|Actual|Plan|Difference at six decimals|
|---|---:|---:|---:|
|eligible_users|543.000000|547.000000|-4.000000|
|precision_at_10|0.035543|0.035649|-0.000106|
|recall_at_10|0.059261|0.058993|+0.000268|
|ndcg_at_10|0.059236|0.059406|-0.000170|

Catalog coverage 0.924%. Mean DCG@10 0.189143.

Counts are easy to explain and work for new users. All users share one ordering, so exposure favors hits and misses niche preferences. Phase 3 should compare personalized ranking and long-tail coverage on the same validation users.

## User 1

1. Shawshank Redemption, The (1994) (239 positive votes)
2. Silence of the Lambs, The (1991) (206 positive votes)
3. Schindler's List (1993) (148 positive votes)
4. Godfather, The (1972) (145 positive votes)
5. Lord of the Rings: The Fellowship of the Ring, The (2001) (135 positive votes)
6. Lord of the Rings: The Return of the King, The (2003) (133 positive votes)
7. Terminator 2: Judgment Day (1991) (132 positive votes)
8. Lord of the Rings: The Two Towers, The (2002) (120 positive votes)
9. Apollo 13 (1995) (116 positive votes)
10. Seven (a.k.a. Se7en) (1995) (114 positive votes)

## User 2

1. Forrest Gump (1994) (227 positive votes)
2. Pulp Fiction (1994) (217 positive votes)
3. Matrix, The (1999) (208 positive votes)
4. Silence of the Lambs, The (1991) (206 positive votes)
5. Star Wars: Episode IV - A New Hope (1977) (190 positive votes)
6. Fight Club (1999) (159 positive votes)
7. Star Wars: Episode V - The Empire Strikes Back (1980) (156 positive votes)
8. Braveheart (1995) (154 positive votes)
9. Schindler's List (1993) (148 positive votes)
10. Godfather, The (1972) (145 positive votes)

## User 3

1. Shawshank Redemption, The (1994) (239 positive votes)
2. Forrest Gump (1994) (227 positive votes)
3. Pulp Fiction (1994) (217 positive votes)
4. Matrix, The (1999) (208 positive votes)
5. Silence of the Lambs, The (1991) (206 positive votes)
6. Star Wars: Episode IV - A New Hope (1977) (190 positive votes)
7. Fight Club (1999) (159 positive votes)
8. Star Wars: Episode V - The Empire Strikes Back (1980) (156 positive votes)
9. Braveheart (1995) (154 positive votes)
10. Schindler's List (1993) (148 positive votes)

## User 4

1. Shawshank Redemption, The (1994) (239 positive votes)
2. Forrest Gump (1994) (227 positive votes)
3. Braveheart (1995) (154 positive votes)
4. Schindler's List (1993) (148 positive votes)
5. Godfather, The (1972) (145 positive votes)
6. Usual Suspects, The (1995) (143 positive votes)
7. Star Wars: Episode VI - Return of the Jedi (1983) (141 positive votes)
8. Toy Story (1995) (138 positive votes)
9. Jurassic Park (1993) (138 positive votes)
10. Lord of the Rings: The Fellowship of the Ring, The (2001) (135 positive votes)

## User 5

1. Forrest Gump (1994) (227 positive votes)
2. Matrix, The (1999) (208 positive votes)
3. Silence of the Lambs, The (1991) (206 positive votes)
4. Star Wars: Episode IV - A New Hope (1977) (190 positive votes)
5. Fight Club (1999) (159 positive votes)
6. Star Wars: Episode V - The Empire Strikes Back (1980) (156 positive votes)
7. Godfather, The (1972) (145 positive votes)
8. Raiders of the Lost Ark (Indiana Jones and the Raiders of the Lost Ark) (1981) (141 positive votes)
9. Star Wars: Episode VI - Return of the Jedi (1983) (141 positive votes)
10. American Beauty (1999) (141 positive votes)