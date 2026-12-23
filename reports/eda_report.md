# MovieLens exploration

Full snapshot for description only.

**movies** | 9,742 rows by 3 columns, 0 duplicate rows, 0 missing cells.

**ratings** | 100,836 rows by 4 columns, 0 duplicate rows, 0 missing cells.

**tags** | 3,683 rows by 4 columns, 0 duplicate rows, 0 missing cells.

**links** | 9,742 rows by 3 columns, 0 duplicate rows, 8 missing cells.

610 viewers rated 9,724 distinct films. Mean 3.5016, median 3.5, sample SD 1.0425. 48.18% are positive.

![How viewers use the rating scale](figures/01_rating_distribution.png)

4.0 stars is the most frequent score with 26,818 ratings.

![Viewer activity spans several orders of magnitude](figures/02_user_activity_distribution.png)

User 414 logged 2,698 ratings versus a median of 70.5. 109 histories have fewer than 30 ratings.

![Most rated titles attract few votes](figures/03_movie_popularity_distribution.png)

3,446 films have just one rating and 18 have none. The latter need content features for cold start.

![Most frequently rated films](figures/04_top_20_most_rated_movies.png)

Forrest Gump (1994) leads with 329 ratings. The top 20 account for 4.70% of events.

![Highest mean ratings among films with 50+ votes](figures/05_top_20_highest_rated_movies.png)

Shawshank Redemption, The (1994) leads at 4.429 stars among 450 qualifying films.

![Catalog breadth by genre](figures/06_genre_distribution.png)

Drama appears on 4,361 films. 34 films have no listed genre.

![Mean viewer rating by genre](figures/07_average_rating_by_genre.png)

Film-Noir has the highest average at 3.92 from 870 events. Different sample sizes limit comparisons.

![Genre co-occurrence across the catalog](figures/08_genre_heatmap.png)

Comedy and Drama are the most common pair with 1,013 shared films.

![Rating activity by calendar year](figures/09_ratings_over_time.png)

Activity peaked in 2000 with 10,061 ratings. The last observation is 2018-09-24.

![Film releases in five-year bins](figures/10_movie_release_year_distribution.png)

The median release year is 1999. 13 missing years are left unknown.

![Availability of viewer tags](figures/11_tag_coverage.png)

1,589 unique tags cover 1,572 films (16.14%). 8,170 films lack tags, so tag-only retrieval would miss most titles.

![How quickly exposure falls with catalog rank](figures/12_long_tail_distribution.png)

6,074 films have one to four votes. The top 100 capture 16.05% of all votes. Popularity ranking can reinforce this exposure bias.

![Observed share of all viewer and film pairs](figures/13_user_item_sparsity.png)

610 x 9,742 gives 5,942,620 possible pairs. Density is 1.6968% and sparsity is 98.3032%. Sparse overlap makes similarities noisy. Unknown pairs are never dislikes.

New viewers lack history and unrated films lack behavioral evidence. Use explicit genre preferences for cold start and track catalog coverage alongside ranking quality. Keep descriptive aggregates out of training.