# MovieLens Phase 1 audit

PASS

| Measure | Expected | Actual |
|---|---:|---:|
| Users | 610 | 610 |
| Ratings | 100836 | 100836 |
| Movies | 9742 | 9742 |
| Rated movies | 9724 | 9724 |
| Tag events | 3683 | 3683 |
| Links | 9742 | 9742 |

Rating range: 0.5 to 5.0 (half-star scale).
Unrated catalog movies: 18.
Optional TMDb IDs missing: 8. Left missing.

## Exceptions (expected zero)

- Duplicate user/movie ratings: 0
- Repeated movie IDs in movies: 0
- Repeated movie IDs in links: 0
- Movies without link rows: 0
- Invalid ratings: 0
- Invalid IMDb IDs: 0
- movies duplicate rows: 0
- movies unknown movie IDs: 0
- movies.movieId missing: 0
- movies.title missing: 0
- movies.genres missing: 0
- ratings duplicate rows: 0
- ratings unknown movie IDs: 0
- ratings invalid timestamps: 0
- ratings.userId missing: 0
- ratings.movieId missing: 0
- ratings.rating missing: 0
- ratings.timestamp missing: 0
- tags duplicate rows: 0
- tags unknown movie IDs: 0
- tags invalid timestamps: 0
- tags.userId missing: 0
- tags.movieId missing: 0
- tags.tag missing: 0
- tags.timestamp missing: 0
- links duplicate rows: 0
- links unknown movie IDs: 0
- links.movieId missing: 0
- links.imdbId missing: 0
