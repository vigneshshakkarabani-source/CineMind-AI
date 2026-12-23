"""Exact normalized lookup first, suggestions always require confirmation."""
import re
import unicodedata
from collections import defaultdict
from rapidfuzz import process, fuzz


class MovieTitleResolver:
    def __init__(self,engine,settings):
        self.engine,self.settings = engine,settings
        self.lookup = defaultdict(list)
        self.years = {}
        for i,title in zip(engine.pop.ids.tolist(),engine.pop.titles):
            year = re.search(r"\((\d{4})\)\s*$",title)
            self.years[i] = int(year[1]) if year else None
            name = re.sub(r"\s*\(\d{4}\)\s*$","",title)
            for alias in {name,re.sub(r"\s+\([^)]*\)","",name)}:
                key = self.normalize_title(alias)
                if key and i not in self.lookup[key]:
                    self.lookup[key].append(i)

    @staticmethod
    def normalize_title(text):
        s = unicodedata.normalize("NFKD",text.casefold())
        s = "".join(c for c in s if not unicodedata.combining(c))
        s = re.sub(r"^(.+),\s*(the|an|a)$",r"\2 \1",s.strip())
        return " ".join(re.findall(r"\w+",s.replace("'","").replace("&"," and ")))

    def get_movie_by_id(self,i):
        return self.engine.get_movie_details(i)

    def _query(self,text):
        year = re.search(r"\s+\(?(\d{4})\)?$",text.strip())
        return self.normalize_title(text[:year.start()] if year else text),int(year[1]) if year else None

    def search_movies(self,text):
        key,year = self._query(text)
        ids = self.lookup.get(key,[])
        if key and not ids:
            ids = list(dict.fromkeys(i for name,items in self.lookup.items() if key in name for i in items))
        return [i for i in ids if year is None or self.years[i]==year]

    def suggest_matches(self,text):
        key,_ = self._query(text)
        pairs = process.extract(key,list(self.lookup),scorer=fuzz.ratio,
            score_cutoff=self.settings.suggestion_threshold,limit=self.settings.max_choices)
        return list(dict.fromkeys(i for name,_,_ in pairs for i in self.lookup[name]))[:self.settings.max_choices]

    def resolve_title(self,text):
        key,_ = self._query(text)
        matches = self.search_movies(text)
        if len(matches)==1 and key in self.lookup:
            return matches[0],[],""
        if matches:
            return None,matches[:self.settings.max_choices],"Which title did you mean?"
        choices = self.suggest_matches(text)
        close = choices and max(fuzz.ratio(key,self.normalize_title(re.sub(r"\s*\(\d{4}\)$","",
            self.get_movie_by_id(i)["title"]))) for i in choices)>=self.settings.fuzzy_threshold
        return None,choices,("Did you mean one of these?" if close else "Title not found. Please confirm a title and year.")

    def resolve_multiple_titles(self,titles):
        return [self.resolve_title(t) for t in titles]
