"""Build release inputs with the original Windows export format on any OS."""
from movielens_baseline import validated, DATA, movie_features, rating_features, training_stats, chronological_split
from src.evaluation.final_training import check,train


def main():
    tables = validated()
    films,genres = movie_features(tables['movies'])
    events = rating_features(tables['ratings'])
    history,val,test = chronological_split(events)
    movies,users = training_stats(history,films)
    DATA.mkdir(parents=True,exist_ok=True)
    for name,frame in dict(train=history,validation=val,test=test,movies_processed=films,
            movies_genres=genres,ratings_processed=events,movie_stats_train=movies,user_stats_train=users).items():
        path = DATA/(name+'.csv')
        if not path.exists():
            frame.to_csv(path,index=False,lineterminator='\r\n')
    check()
    train()


if __name__=='__main__':
    main()

