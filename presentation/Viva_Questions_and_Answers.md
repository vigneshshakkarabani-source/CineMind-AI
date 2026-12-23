# A · Machine learning fundamentals

**1. What does a recommender do?**

It ranks candidate items for a viewer using evidence such as feedback and item features.

**2. Where is supervision used?**

Observed star ratings are regression targets for factorization.

**3. What is explicit feedback?**

A deliberate signal such as a star rating or a Like action.

**4. What makes the matrix sparse?**

Only 100,836 of 5,942,620 viewer and movie pairs have ratings.

**5. Why avoid filling gaps with zero?**

Unrated titles may be unseen. Zero would introduce artificial negative evidence.

**6. What is cold start?**

There is too little history for a new viewer or film. Seeds and genres can help.

**7. Why distinguish prediction and ranking?**

A small rating error need not put relevant titles near the top.

# B · Recommendation algorithms

**8. How is popularity scored?**

Count ratings of at least four stars in the fitting history.

**9. What is collaborative filtering?**

It uses patterns across viewers and films to estimate unseen preferences.

**10. How is the rating matrix factorized?**

A viewer vector and movie vector produce a dot product added to global and individual biases.

**11. What are latent factors?**

Learned coordinates capturing rating patterns. Individual coordinates have no guaranteed semantic meaning.

**12. What do biases capture?**

Some viewers rate generously and some movies attract higher scores overall.

**13. Why use L2 penalties?**

They discourage excessive parameter magnitudes and can limit overfitting.

**14. How does SGD work here?**

Shuffle observations, compute errors and accumulate regularized updates in batches of 128.

**15. What is cosine similarity?**

The dot product divided by the product of vector norms, comparing directions.

**16. How does content scoring work?**

Compare a movie’s binary genres with the viewer’s positive or explicitly supplied profile.

**17. Why use percentile ranks?**

They combine scores with different scales on the same candidate set.

**18. Why did the hybrid tie factors?**

The validation-selected CF weight was exactly one. Genre rank had no influence.

# C · Dataset and evaluation

**19. Why ml-latest-small?**

It supports full-catalog experiments and local demonstrations with 610 viewers and 9,742 films.

**20. Why split by time?**

It simulates recommending after a viewer’s earlier history.

**21. Why did counts differ from plan?**

Five equal timestamp cutoffs placed 58 additional events in test. No group was split.

**22. How was leakage limited?**

Fit on earlier interactions, select on validation, freeze settings and refit before test scoring.

**23. Who was eligible?**

562 viewers with at least five combined ratings and one held-out rating of four or higher.

**24. How is precision computed?**

Divide relevant top-ten hits by ten.

**25. How is recall computed?**

Divide relevant hits by the viewer’s held-out positive count.

**26. Why use NDCG?**

It discounts late hits and normalizes by the ideal ranking for that viewer.

**27. What is catalog coverage?**

Distinct recommendations divided by all 9,742 films. Popularity reached 101.

**28. Why separate validation and test?**

Validation guides model choices. The final holdout estimates performance after those choices.

# D · Conversational AI

**29. What does NLP do here?**

It identifies requests, titles, references, dates and genre changes.

**30. What is the optional LLM role?**

Extract structured intent for unresolved language. Catalog ranking stays local.

**31. Why require structured JSON?**

Schemas reject invalid types and actions before they can affect state.

**32. How is preference memory implemented?**

A temporary server-side session stores filters, seeds, feedback and the previous list.

**33. What does skip horror mean?**

It adds a genre exclusion. Skipping a specific film instead excludes that ID.

**34. How are hallucinations limited?**

Resolve titles locally, use known IDs and describe available evidence through templates.

**35. What if an external provider fails?**

The parser can fall back to offline rules. Unresolved cases may require clarification.

**36. What do the conversation results prove?**

All twenty scripted HTTP checks passed. User satisfaction remains unmeasured.

# E · Application development

**37. Why FastAPI?**

It serves typed requests and generates interactive API documentation.

**38. Why Streamlit?**

It supports fast development of interactive Python views and analytical charts.

**39. How are REST endpoints used?**

GET reads data. POST requests create sessions or apply state changes.

**40. What does Pydantic validate?**

Request fields, response structures and parsed intent constraints.

**41. Why serialize models?**

Trusted joblib bundles avoid retraining during ordinary startup or requests.

**42. How does Compose connect the services?**

Streamlit sends requests to the backend service on port 8000.

**43. What protects the local API?**

Loopback binding, input validation, deadlines, limited bodies and optional quotas. Hosting also needs authentication.

# F · Project defense

**44. What distinguishes this project?**

It pairs a sealed full-catalog comparison with reversible conversational controls and auditable explanations.

**45. Why deploy popularity?**

It had the best validation NDCG of 0.059236 and needs no personal rating estimates.

**46. How did the models perform?**

Test NDCG was 0.049435 for popularity, 0.041844 for factors and hybrid and 0.006324 for genre cosine.

**47. Was the lead conclusive?**

The paired 95% interval against factors included zero.

**48. Give a failure example.**

Viewer 544 had ten held-out positives but none of the four top-ten lists contained one.

**49. What limits scalability?**

Full-catalog scoring and in-process sessions. A larger deployment could retrieve candidates first and share session storage.

**50. What comes next?**

Test richer metadata, newer temporal data and real viewer satisfaction under an explicitly consented study.
