import pytest
from src.conversation.context_resolver import ContextResolver


@pytest.mark.parametrize("words,expected",[("the first movie",[10]),("second one",[20]),
    ("last movie",[50]),("number 3",[30]),("first two movies",[10,20]),
    ("remove number five",[50]),("first and third",[10,30])])
def test_positions(words,expected):
    c = ContextResolver()
    assert [c.resolve(r,[10,20,30,40,50]) for r in c.references(words)]==expected


def test_ambiguous():
    c = ContextResolver()
    for text,ids in [("first",[]),("that movie",[1,2]),("number 3",[1])]:
        with pytest.raises(ValueError):
            c.resolve(c.references(text)[0],ids)
    assert c.resolve(c.references("it")[0],[8])==8
