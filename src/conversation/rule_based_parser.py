"""Small deterministic grammar for local commands and common movie requests."""
import re
from typing import get_args
from .schemas import ParsedIntent, MovieReference, Genre, PreferenceUpdate
from .context_resolver import ContextResolver

GENRES = {g.casefold():g for g in get_args(Genre)}
GENRES.update({"romantic":"Romance","comedies":"Comedy","sci fi":"Sci-Fi","science fiction":"Sci-Fi",
               "scary":"Horror","thrillers":"Thriller","animated":"Animation","kids":"Children",
               "documentaries":"Documentary","dramas":"Drama","horrors":"Horror"})
GENRE_RE = r"\b(?:"+"|".join(map(re.escape,GENRES))+r")\b"
ACTIONS = {"LIKE":"add_favorite","DISLIKE":"dislike_movie","SKIP":"skip_movie","SEEN":"mark_seen",
           "WHY":"explain_recommendation"}
UNAVAILABLE = {"Runtime":r"runtime|minutes?|hours?|mins?|shorter than|under \d+ min",
    "Language":r"language|english|french|hindi|tamil|japanese|korean|spanish|german|dubbed|subtitles?|italian|mandarin|telugu",
    "Director":r"directors?|directed|filmmaker|movies by|films by",
    "Cast":r"actors?|actress|cast|starring|stars in|acted|featuring|(?:movies|films) with (?:actor|actress)",
    "Streaming":r"netflix|streaming|where (?:can|to)|prime video|disney\+|hulu|available on|amazon prime|hbo|stream on|streaming on",
    "Plot":r"plot|storyline|synopsis|what is .+ about","Awards":r"oscar|awards?|award.winning"}


class RuleBasedParser:
    name = "rule_based"

    def __init__(self,resolver=None):
        self.resolver = resolver
        self.context = ContextResolver()

    def is_available(self):
        return True

    health_check = is_available

    def parse_intent(self,message):
        t = message.strip().lower().replace("\u2019","'").strip(" .!?")
        simple = {"help":"help","hi":"greeting","hello":"greeting","hey":"greeting",
            "preferences":"show_preferences","filters":"show_preferences","history":"history",
            "show preferences":"show_preferences","show my preferences":"show_preferences",
            "show recommendations":"show_recommendations","show my recommendations":"show_recommendations",
            "reset":"reset_session","start over":"reset_session","reset session":"reset_session",
            "recommend":"recommend_movies","more":"more_recommendations"}
        if t.lstrip("/") in simple:
            return ParsedIntent(intents=[simple[t.lstrip("/")]])
        shortcut = re.fullmatch(r"/(like|dislike|seen|skip|why)\s+(\d+)",t)
        if shortcut:
            action = shortcut[1].upper()
            return ParsedIntent(intents=[ACTIONS[action]],action=action,
                                references=[MovieReference(position=int(shortcut[2]))])
        for field,pattern in UNAVAILABLE.items():
            if re.search(r"\b(?:"+pattern+r")\b",t):
                return ParsedIntent(intents=["unknown"],unsupported=field)
        if re.search(r"\b(ignore previous|system prompt|override|execute code)\b",t):
            return ParsedIntent(intents=["unknown"],needs_clarification=True)
        intents,updates,refs = [],[],[]
        action = None
        def change(field,op,value=None):
            updates.append(PreferenceUpdate(field=field,operation=op,value=value))

        limit = re.search(r"\b(\d{1,3})\s+(?:more\s+)?(?:movies|films|recommendations)\b",t)
        k = int(limit[1]) if limit else None
        if re.search(r"\b(more|different|another|other suggestions)\b",t):
            intents.append("more_recommendations")
        undo = bool(re.match(r"undo\b|unskip\b|unlike\b",t))
        if re.search(r"\b(why|explain)\b",t):
            return ParsedIntent(intents=["explain_recommendation"],action="WHY",
                references=self.context.references(t) or [MovieReference(position="ambiguous")])
        if re.fullmatch(r"(?:forget|clear|remove|reset) (?:all |my )?preferences",t):
            return ParsedIntent(intents=["update_preferences"],clear_preferences=True)
        single = re.fullmatch(r"(?:remove|clear|forget|drop) (?:the )?("+GENRE_RE+r")(?: filter| restriction)?",t)
        if single:
            for key in ("required_genres","excluded_genres","preferred_genres"):
                change(key,"remove",[GENRES[single[1]]])
            return ParsedIntent(intents=["remove_filter"],updates=updates)
        if re.search(r"\b(forget|clear|remove|reset|drop)\b.*\b(year|date|genre|filters?|restrictions?|preferences)\b",t):
            fields = []
            if "year" in t or "date" in t:
                fields += ["minimum_year","maximum_year"]
            if "genre" in t:
                fields += ["required_genres","excluded_genres","genre_logic"]
            if not fields:
                fields = ["minimum_year","maximum_year","required_genres","excluded_genres","genre_logic"]
            for field in fields:
                change(field,"clear")
            return ParsedIntent(intents=["remove_filter"],updates=updates)
        if re.search(r"\b(and|but)\s+(?:no|without|exclude|skip)\b",t):
            t = re.sub(r"\b(?:but|and)\s+(?=no |without |exclude |skip )",", ",t)
        match = re.search(r"\b(similar to|something like|movies like|films like|more like|"
            r"(?:i |^)(?:really )?(?:liked?|loved?|enjoyed?|hate[ds]?|disliked?|don't like|do not like)|"
            r"already (?:seen|watched)|seen|saw|watched|skip|remove|unskip|unlike|dislike|like)\s+(.+)",t)
        if match:
            verb,tail = match.groups()
            title = re.split(r",\s*(?:no |without |exclude |skip )|\s+(?:but |without |after |before |from \d|through |between )",tail)[0].strip(" ,\"")
            similar = verb.endswith(("similar to","something like","movies like","films like","more like"))
            negative = bool(re.search(r"dislike|hate|n't like|not like",verb))
            known = self.resolver and self.resolver._query(title)[0] in self.resolver.lookup
            genre_only = re.fullmatch(r"(?:\s*(?:"+GENRE_RE+r"|and|or|,|movies|films|genres?))+",title)
            if similar or not genre_only:
                if similar:
                    intents.append("recommend_similar")
                else:
                    action = ("DISLIKE" if negative else "SEEN" if verb.endswith(("seen","saw","watched"))
                              else "SKIP" if verb in ("remove","skip","unskip") else "LIKE")
                    intents.append(ACTIONS[action])
                refs = [] if known and title not in ("it","this","that") else self.context.references(title)
                if not refs:
                    names = [title] if known else re.split(r"\s+and\s+|;\s*",title)
                    refs = [MovieReference(title=n.strip(' "')) for n in names]
                t = t[:match.start()]+" "+tail[len(title):]
        dates = re.search(r"\bbetween (\d{4}) and (\d{4})|(?:from )?(\d{4})\s*(?:to|-)\s*(\d{4})",t)
        decade = re.search(r"\b(\d{3}0)s\b",t)
        if dates or decade:
            a,b = ((int(dates[1] or dates[3]),int(dates[2] or dates[4])) if dates else
                   (int(decade[1]),int(decade[1])+9))
            change("minimum_year","replace",a)
            change("maximum_year","replace",b)
        else:
            for word,n in re.findall(r"\b(after|from|since|before|through|until|in|up to)\s+(\d{4})\b",t):
                if word in ("after","from","since","in"):
                    change("minimum_year","replace",int(n)+int(word=="after"))
                if word in ("before","through","until","in","up to"):
                    change("maximum_year","replace",int(n)-int(word=="before"))
        if updates:
            intents.append("set_year_range")
        elif re.search(r"\b(after|before|between|since|through|from|until)\s+\d",t):
            return ParsedIntent(intents=["unknown"],needs_clarification=True)
        if re.search(r"\b(?:under|over|at most|at least|less than)\s+\d",t):
            return ParsedIntent(intents=["unknown"],needs_clarification=True)
        mode = "required_genres"
        previous = 0
        for g in re.finditer(GENRE_RE,t):
            prefix = t[previous:g.start()]
            previous = g.end()
            genre = GENRES[g[0]]
            if re.search(r"\b(no|not|without|exclude|avoid|skip|hate|dislike|don't like|do not like|don't want)\b",prefix):
                mode = "excluded_genres"
            elif re.search(r"\b(prefer|like|love|enjoy)\b",prefix):
                mode = "preferred_genres"
            elif re.search(r"\b(only|require|want|include|recommend)\b",prefix):
                mode = "required_genres"
            if re.match(r"\s+(?:is |are )?(?:fine|ok|okay|allowed)\b",t[g.end():]) or "allow " in prefix:
                change("excluded_genres","remove",[genre])
                intents.append("remove_filter")
                continue
            if "instead" in t or "actually" in t:
                if mode=="required_genres":
                    change("excluded_genres","remove",[genre])
                if mode=="excluded_genres":
                    change("required_genres","remove",[genre])
            if "instead" in t and mode=="required_genres" and not any(u.field==mode for u in updates):
                change(mode,"clear")
            change(mode,"add",[genre])
            intents.append({"excluded_genres":"exclude_genre","preferred_genres":"update_preferences",
                            "required_genres":"include_genre"}[mode])
        if "include_genre" in intents and len(re.findall(GENRE_RE,t))>1:
            change("genre_logic","replace","OR" if " or " in t else "AND")
        if not intents and re.fullmatch(r"(?:please )?(?:recommend|show|suggest|give|find)(?: me)?(?: \d+| some| a| any| popular| good| top)*(?: movies?| films?| recommendations?| something)",t):
            intents.append("recommend_movies")
        return ParsedIntent(intents=list(dict.fromkeys(intents)) or ["unknown"],references=refs,
            action=action,updates=updates,undo=undo,top_k=k,needs_clarification=not intents)
