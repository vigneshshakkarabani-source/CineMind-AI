"""Deterministic, catalog-backed chat phrasing."""
from .preference_manager import FILTERS, PreferenceManager

HELP = ("Try 'I like Shutter Island', 'Action or Comedy after 2010', 'No horror' or "
        "'I saw the first movie'. Commands /help /preferences /filters /history /recommend "
        "/more /like 1 /dislike 2 /seen 3 /skip 4 /why 1 /reset /exit.")


def snapshot(state):
    prefs = PreferenceManager(state).get_active_preferences()
    filters = {k:prefs.pop(k) for k in FILTERS}
    if not filters["required_genres"]:
        filters.pop("genre_logic")
    return prefs,{k:v for k,v in filters.items() if v}


def summary(state):
    prefs,filters = snapshot(state)
    return ", ".join(k.replace("_"," ")+" = "+str(v) for k,v in {**prefs,**filters}.items() if v) or "No active preferences."


def explain_chat(e):
    if e.get("source_title"):
        prefix = "You liked " if e["liked_source"] else "You selected "
        text = prefix+e["source_title"]+". Both films share "+", ".join(e["shared_genres"])+"."
    elif e["matching_preferences"]:
        text = "Matches your preference for "+", ".join(e["matching_preferences"])+"."
    elif e["model"]=="collaborative":
        text = "Ranked using patterns in training ratings, including yours."
    else:
        text = f"{e['positive_count']} viewers gave this film at least four stars in training."
    if e["required_matches"]:
        text += " Matches "+", ".join(e["required_matches"])+"."
    if e["year_filtered"]:
        text += f" Released in {e['year']}."
    if e["penalty"]>0:
        text += " Genre overlap with a dislike lowered its score."
    return text
