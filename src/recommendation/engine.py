"""Offline model routing, catalog lookup and temporary preferences."""
from src.utils.model_utils import ART,OUT,DIRECTIONS,identity,load_checked,read
from src.models.popularity import PopularityRecommender


class RecommendationEngine:
    def __init__(self,final=None):
        if final is None:
            final = (ART/"final/model_manifest.json").is_file() and not (ART/"collaborative/model.joblib").is_file()
        self.final = final
        if final:
            from src.evaluation.final_training import load_final,CONFIG
            self.models = load_final()
            self.pop = self.models["popularity"]
            self.selection = read(CONFIG)["selection"]
            return
        current = identity()
        self.selection = read(OUT/"best_model.json")
        if any(self.selection[k]!=v for k,v in current.items()):
            raise ValueError("Selection does not match catalog or data")
        self.models = {k:load_checked(ART/d/"model.joblib",current) for k,d in DIRECTIONS.items()}
        self.pop = PopularityRecommender.load_model(ART/"popularity_model.pkl")
        self.models["popularity"] = self.pop
        if any(m.index!=self.pop.index or m.seen!=self.pop.seen or m.genres!=self.pop.genres or
               m.titles!=self.pop.titles or (m.votes!=self.pop.votes).any() for m in self.models.values()):
            raise ValueError("Incompatible catalog or history")

    def recommend(self,user_id=None,top_k=10,model="auto",favorite_movie_ids=None,
                  preferred_genres=None,exclude_ids=None):
        content = self.models["content"]
        seeds = list(favorite_movie_ids or [])
        genres = list(preferred_genres or [])
        usable = (content.build_profile_from_movies(seeds)+content.build_profile_from_genres(genres)).any()
        reason = "Manual selection"
        if model=="auto":
            if usable:
                model,reason = "content","Explicit movie or genre preferences"
            elif len(self.pop.seen.get(user_id,()))>=5:
                model,reason = self.selection["model"],"Highest validation NDCG@10 for returning users"
            elif content.build_user_profile(user_id).any():
                model,reason = "content","Short history with positive ratings"
            else:
                model,reason = "popularity","Insufficient history and no usable preferences"
        if model not in self.models:
            raise ValueError("Unknown model")
        data = self.models[model].recommend(user_id,top_k,exclude_ids=exclude_ids,
                       favorite_movie_ids=seeds,preferred_genres=genres).to_dict("records")
        for item in data:
            item["evidence"]["selection"] = reason
            if reason.startswith("Insufficient"):
                item["evidence"]["fallback"] = reason
        return data

    def recommend_for_new_user(self,favorite_movie_ids=None,preferred_genres=None,top_k=10,exclude_ids=None):
        return self.recommend(None,top_k,"auto",favorite_movie_ids,preferred_genres,exclude_ids)

    def find_similar_movies(self,movie_id,top_k=10):
        return self.models["content"].recommend_similar_movies(movie_id,top_k).to_dict("records")

    def compare_models(self,user_id,top_k=10):
        return {key:self.recommend(user_id,top_k,key) for key in self.models}

    def get_movie_details(self,movie_id):
        j = self.pop.index.get(movie_id)
        if j is None:
            return None
        return dict(movieId=int(movie_id),title=self.pop.titles[j],genres=self.pop.genres[j],
                    positive_count=int(self.pop.votes[j]))

    def search_movies(self,query):
        text = query.strip().casefold()
        return [self.get_movie_details(i) for i,t in zip(self.pop.ids,self.pop.titles)
                if text and text in t.casefold()]
