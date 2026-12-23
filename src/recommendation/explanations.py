"""Evidence templates shared by all offline recommenders."""


def explain(model: str, evidence: dict) -> str:
    genres = ", ".join(evidence.get("shared_genres", []))
    reason = evidence.get("fallback")
    count = evidence["positive_count"]
    if model == "popularity" or reason:
        noun = "viewer" if count==1 else "viewers"
        return (f"{reason}. " if reason else "") + f"{count} training {noun} rated this film at least four stars."
    if model == "content" or evidence.get("strategy")=="content":
        return f"Matching genres include {genres}." if genres else "No matching genre remains."
    if model == "collaborative":
        return "The rating estimate uses your history and patterns across training viewers."
    return (f"Weighted rank contributions are {evidence['cf_contribution']:.3f} from ratings "
            f"and {evidence['content_contribution']:.3f} from genres." +
            (f" Matching genres include {genres}." if genres else ""))
