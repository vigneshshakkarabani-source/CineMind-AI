# CineMind AI · Three minutes

## 0:00–0:30 — Problem Statement

Have you ever spent more time choosing a movie than watching one? Search works when you know a title. A popular list helps when you have no ideas. But what if you want something like a film you loved, with a few changes for tonight? CineMind AI lets you start with that film and refine the list as you go.

## 0:30–1:15 — Data and Measured Results

MovieLens gives us 100,836 ratings from 610 viewers across 9,742 titles. I compared positive vote counts, matrix factorization, genre similarity and a hybrid. I kept each viewer’s latest ratings for a final check, froze the choices on validation and refitted on 91,061 earlier ratings. Among 562 eligible viewers, popularity led with NDCG at ten of 0.049435. Factors and the hybrid tied near 0.04184. Genre similarity reached more titles, but it recovered fewer favorites. Popularity was already the validation winner. That is why the app starts there until you give it a preference.

## 1:15–2:45 — Live Application Demonstration

Open Home. I’ll reset this anonymous session and open AI Movie Assistant. Let’s start with “I liked Shutter Island.” The app finds the actual movie and uses its genres. Look at the first two recommendations.

Now I’ll add “Only movies from 2000 onward.” Watch the year chip appear. I’ll add “Skip horror.” Both restrictions are active and the favorite is still there. The app checks the catalog before ranking.

I’ve already seen the first movie. I’ll mark it Seen. Watch it leave the list and another film move up. Why this one? I’ll click Why and show the reason attached to the film.

I’ve changed my mind about horror. I’ll type “Remove the Horror restriction.” The Horror chip disappears. The year and the movie I liked are still there. I don’t have to start the search again.

## 2:45–3:00 — Limitations and Conclusion

About 98% of ratings are missing and the catalog ends in 2018. Favorites help new viewers start. Next, I would add richer metadata and test whether real viewers choose a movie faster.
