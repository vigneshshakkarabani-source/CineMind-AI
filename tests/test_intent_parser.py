import pytest


@pytest.mark.parametrize("message,field,value",[
    ("After 2010","minimum_year",2011),("From 2010","minimum_year",2010),
    ("Before 2020","maximum_year",2019),("Through 2020","maximum_year",2020),
    ("Show me comedy movies from the 1990s","maximum_year",1999),
    ("Only movies released between 2000 and 2015","minimum_year",2000),
    ("I don't like romantic movies","excluded_genres",["Romance"])])
def test_ranges(assistant,message,field,value):
    p = assistant.parser.local.parse_intent(message)
    assert any(u.field==field and u.value==value for u in p.updates)


def test_multi(assistant):
    parse = assistant.parser.local.parse_intent
    p = parse("Recommend something like Shutter Island but no horror")
    assert set(p.intents)=={"recommend_similar","exclude_genre"}
    assert p.references[0].title=="shutter island"
    assert parse("I have already seen the first movie").action=="SEEN"
    assert parse("Start over").intents==["reset_session"]
    assert parse("What is the weather?").needs_clarification
    assert parse("recommend a film under 90 minutes").unsupported=="Runtime"
