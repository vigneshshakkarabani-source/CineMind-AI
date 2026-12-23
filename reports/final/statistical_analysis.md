# User-level NDCG@10

| model | mean | median | std | hit_pct | zero_pct |
|---|---|---|---|---|---|
| popularity | 0.049435 | 0.0 | 0.118467 | 20.640569 | 79.359431 |
| content | 0.006324 | 0.0 | 0.042535 | 3.558719 | 96.441281 |
| collaborative | 0.041844 | 0.0 | 0.109454 | 18.86121 | 81.13879 |
| hybrid | 0.041844 | 0.0 | 0.109454 | 18.86121 | 81.13879 |

Sample SD. Paired mean differences (A minus B), 95% percentile intervals from 5,000 user resamples, seed 42. Exploratory comparisons without multiplicity adjustment. Intervals condition on the fitted models.

| A | B | Difference | Lower | Upper |
|---|---|---|---|---|
| popularity | content | 0.043111 | 0.032545 | 0.053816 |
| popularity | collaborative | 0.007591 | -5.9e-05 | 0.015049 |
| popularity | hybrid | 0.007591 | -5.9e-05 | 0.015049 |
| content | collaborative | -0.03552 | -0.045666 | -0.025591 |
| content | hybrid | -0.03552 | -0.045666 | -0.025591 |
| collaborative | hybrid | 0.0 | 0.0 | 0.0 |

Activity uses combined counts below 50, 50–149 and 150 or more.

| activity | model | users | ndcg | precision | recall |
|---|---|---|---|---|---|
| Low | collaborative | 220 | 0.037482 | 0.013636 | 0.047197 |
| Low | content | 220 | 0.007209 | 0.003182 | 0.012013 |
| Low | hybrid | 220 | 0.037482 | 0.013636 | 0.047197 |
| Low | popularity | 220 | 0.0482 | 0.018636 | 0.066212 |
| Medium | collaborative | 187 | 0.035189 | 0.02246 | 0.046957 |
| Medium | content | 187 | 0.002195 | 0.002674 | 0.003006 |
| Medium | hybrid | 187 | 0.035189 | 0.02246 | 0.046957 |
| Medium | popularity | 187 | 0.037827 | 0.023529 | 0.040166 |
| High | collaborative | 155 | 0.056062 | 0.054194 | 0.027974 |
| High | content | 155 | 0.010048 | 0.006452 | 0.006293 |
| High | hybrid | 155 | 0.056062 | 0.054194 | 0.027974 |
| High | popularity | 155 | 0.065191 | 0.058065 | 0.027997 |