def test_filters_before_selection(assistant):
    s = assistant.start_session(1)
    assistant.chat(s,"Action and Comedy after 2000")
    result = assistant.chat(s,"No horror")
    assert len(result.recommendations)==10
    ids = set()
    for item in result.recommendations:
        assert {"Action","Comedy"}<=set(item.genres) and "Horror" not in item.genres
        assert item.year>2000 and item.movieId in assistant.engine.pop.index
        assert item.movieId not in assistant.engine.pop.seen[1]
        ids.add(item.movieId)
    assert len(ids)==10
    empty = assistant.chat(s,"After 2050")
    assert not empty.recommendations and empty.needs_clarification
    assert empty.active_filters["minimum_year"]==2051


def test_missing_and_exclusions(assistant):
    s = assistant.sessions.get_session(assistant.start_session())
    f = assistant.ranker.filters
    s.excluded_movie_ids = [1,2]
    s.minimum_year = 1870
    rows = f.eligible(s)
    assert all(f.years[rows]) and not {1,2}.intersection(f.content.ids[rows])
    s.maximum_runtime_minutes = 90
    assert len(f.eligible(s))==0
