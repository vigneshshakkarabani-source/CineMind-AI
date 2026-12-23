# Conversational MovieLens recommender

Help people find a film through dialogue, using explicit feedback and current preferences.

## User stories

1. As a returning viewer, I want suggestions based on my ratings and current mood so I can discover a film I have not rated.
2. As a new viewer, I want to share favorite films or genres so I can get useful suggestions before I have a rating history.
3. When I reject a film, I want to explain why and receive a replacement without seeing that title again in this session.

## Primary metric

NDCG@10 (normalized discounted cumulative gain at rank 10) rewards placing relevant movies early. For offline evaluation, use a chronological holdout per user and exclude previously rated titles. A held-out rating of at least four stars earns one gain unit. Other items earn no observed gain. Unobserved ratings remain unknown and never become negative training labels.

Sum gain divided by log2(rank + 1) for ranks 1 through 10. Divide by the ideal sum for that user's held-out positives, capped at ten. Average across users with at least one positive and report how many were excluded for zero ideal gain. A perfect ranking scores 1. Phase 1 defines the metric only.
