"""Interactive offline MovieLens demo."""
import pandas as pd
from src.recommendation.engine import RecommendationEngine
from src.utils.model_utils import REPORT

MENU = """
========================================
    MOVIELENS RECOMMENDATION SYSTEM
========================================
1. Recommend movies for an existing user
2. Recommend movies for a new user
3. Find similar movies
4. Recommend by preferred genres
5. Compare all recommendation models
6. Display model evaluation results
7. Search for a movie
8. Exit"""


def show(items):
    print("Rank | ID     | Score    | Movie (year) and genres")
    for r in items:
        print(f"{r['rank']:4} | {r['movieId']:6} | {r['score']:8.4f} | {r['title']} "
              f"[{', '.join(r['genres'])}]\n     {r['explanation']}")


def resolve(engine,text):
    if text.isdigit() and engine.get_movie_details(int(text)):
        return int(text)
    matches = engine.search_movies(text)
    if len(matches)==1:
        return matches[0]["movieId"]
    for item in matches[:30]:
        print(item["movieId"],item["title"])
    if not matches:
        raise ValueError("No matching movie")
    selected = int(input("Choose a matching ID: "))
    if selected not in {r["movieId"] for r in matches}:
        raise ValueError("ID does not match")
    return selected


def main():
    try:
        engine = RecommendationEngine()
    except (OSError,ValueError,KeyError,EOFError) as exc:
        print("Run python run_phase3.py to prepare compatible artifacts.",exc)
        return
    while True:
        print(MENU)
        try:
            choice = input("Option: ").strip()
            if choice=="8":
                return
            if choice in ("1","5"):
                uid = int(input("Viewer ID: "))
                if uid<=0:
                    raise ValueError("Use a positive ID")
                if choice=="1":
                    show(engine.recommend(uid))
                else:
                    for name,items in engine.compare_models(uid).items():
                        print(name.upper())
                        show(items)
            elif choice=="2":
                raw = input("Favorite IDs or titles separated by semicolons (blank for popular): ")
                show(engine.recommend_for_new_user([resolve(engine,s.strip()) for s in raw.split(";") if s.strip()]))
            elif choice=="3":
                show(engine.find_similar_movies(resolve(engine,input("Title or ID: ").strip())))
            elif choice=="4":
                names = [s.strip() for s in input("Genres separated by commas: ").split(",")]
                valid = engine.models["content"].vocabulary
                if any(s.casefold() not in {g.casefold() for g in valid} for s in names):
                    raise ValueError("Choose from "+", ".join(valid))
                show(engine.recommend_for_new_user(preferred_genres=names))
            elif choice=="6":
                print(pd.read_csv(REPORT/"model_comparison.csv").to_string(index=False))
            elif choice=="7":
                found = engine.search_movies(input("Title fragment: "))
                if not found:
                    print("No matching movie")
                for item in found[:30]:
                    print(item["movieId"],item["title"],", ".join(item["genres"]))
            else:
                print("Choose 1 through 8")
        except ValueError as exc:
            print("Invalid input.",exc)
        except (EOFError,KeyboardInterrupt):
            return


if __name__=="__main__":
    main()
