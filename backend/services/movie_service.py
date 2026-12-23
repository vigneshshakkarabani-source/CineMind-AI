"""One catalog and one set of aggregate-only validation data per worker."""
import re
import pandas as pd
from src.utils.model_utils import DATA,REPORT,OUT,read
from backend.middleware.error_handler import Problem


class Catalog:
    def __init__(self,manager):
        self.resolver = manager.titles
        engine = manager.engine
        self.genres = engine.models["content"].vocabulary
        self.movies = {}
        from src.evaluation.final_training import STORE
        stats = pd.read_csv(STORE/"movies.csv" if engine.final else DATA/"movie_stats_train.csv").set_index("movieId")
        for m in pd.read_csv(DATA/"movies_processed.csv").itertuples():
            i = m.movieId
            d = engine.get_movie_details(i)
            row = stats.loc[i]
            d.update(clean_title=m.clean_title if pd.notna(m.clean_title) else m.title,
                     year=self.resolver.years[i],training_count=int(row.rating_count),
                     training_average=None if pd.isna(row.mean_rating) else float(row.mean_rating))
            self.movies[i] = d
        self.normalized = {i:self.resolver.normalize_title(m["title"]) for i,m in self.movies.items()}
        self.users = {u.userId:dict(total_ratings=u.total_ratings,mean_rating=u.mean_rating,
                      favorite_genres=([] if pd.isna(u.favorite_genres) else u.favorite_genres.split("|")))
                      for u in pd.read_csv(STORE/"users.csv" if engine.final else DATA/"user_stats_train.csv").itertuples()}
        audit = (REPORT/"data_audit.md").read_text(encoding="utf8")
        totals = {k.lower():int(n) for k,n in re.findall(r"\| (Users|Movies|Ratings) \| \d+ \| (\d+) \|",audit)}
        if totals.get("movies")!=len(self.movies) or len(self.users)!=totals.get("users"):
            raise ValueError("Incompatible audit and catalog")
        totals["genres"] = {name:int(n) for name,n in zip(self.genres,engine.models["content"].features.sum(axis=0))}
        years = [x["year"] for x in self.movies.values() if x["year"]]
        totals.update(first_year=min(years),last_year=max(years))
        ratings = pd.read_csv(DATA/"train.csv",usecols=["rating"]).rating
        if engine.final:
            ratings = pd.concat([ratings,pd.read_csv(DATA/"validation.csv").rating])
        training = dict(ratings=len(ratings),distribution=ratings.value_counts().sort_index().to_dict(),
                        popularity=stats.rating_count.value_counts().sort_index().to_dict())
        config = read(OUT/"best_model.json")
        self.models = dict(available=list(engine.models),selected=config["model"],
                           configuration=config,users=sorted(self.users))
        comparison = REPORT/"model_comparison.json"
        weights = OUT/"hybrid_weight_experiments.csv"
        self.analytics = dict(dataset=totals,training=training,selected=config["model"],configuration=config,
            validation=read(comparison) if comparison.exists() else [],
            final=read(REPORT/"final/test_results.json") if engine.final and (REPORT/"final/test_results.json").exists() else [],
            weights=pd.read_csv(weights).to_dict("records") if weights.exists() else [])

    def get(self,i):
        if i not in self.movies:
            raise Problem(404,"INVALID_MOVIE_ID","The selected movie does not exist.")
        return self.movies[i]

    def search(self,q,include,exclude,minimum,maximum,sort,offset,limit):
        if minimum and maximum and minimum>maximum or set(include)&set(exclude):
            raise Problem(422,"CONFLICT","Check genres and year range.")
        ids = self.movies.keys()
        if q.strip():
            term = self.resolver.normalize_title(q)
            exact = self.resolver.search_movies(q)
            partial = [i for i,name in self.normalized.items() if term and term in name]
            ids = list(dict.fromkeys(exact+partial)) or self.resolver.suggest_matches(q)
        rows = [self.movies[i] for i in ids]
        if include or exclude or minimum or maximum:
            rows = [m for m in rows if set(include)<=set(m["genres"]) and not set(exclude)&set(m["genres"])
                    and (not (minimum or maximum) or m["year"] and (minimum or 0)<=m["year"]<=(maximum or 2100))]
        if sort in ("title","title_desc"):
            rows.sort(key=lambda m:m["clean_title"].casefold(), reverse=sort=="title_desc")
        elif sort!="match":
            field = {"year":"year", "oldest":"year", "popular":"training_count",
                     "least_votes":"training_count", "rating":"training_average",
                     "lowest_rating":"training_average"}[sort]
            direction = -1 if sort in ("year","popular","rating") else 1
            rows.sort(key=lambda m:(m[field] is None, direction*(m[field] or 0), m["movieId"]))
        return dict(total=len(rows),movies=rows[offset:offset+limit])
