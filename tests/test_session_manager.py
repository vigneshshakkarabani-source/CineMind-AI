from datetime import timedelta
import pytest
from src.conversation.schemas import now,ConversationMessage
from src.conversation.session_manager import SessionManager


def test_lifetime_and_isolation():
    clock = [now()]
    m = SessionManager(1,2,lambda:clock[0])
    a,b = m.create_session(1),m.create_session()
    x = m.get_session(a)
    x.liked_movie_ids.append(1)
    x.conversation_history = [ConversationMessage(role="user",text=str(i)) for i in range(5)]
    assert not m.get_session(a).liked_movie_ids
    m.update_session(x)
    with pytest.raises(ValueError):
        m.update_session(x)
    assert len(m.get_conversation_history(a))==2
    assert m.get_session(b).liked_movie_ids==[]
    assert m.reset_session(a).user_id==1 and not m.get_session(a).liked_movie_ids
    assert m.delete_session(b) and m.session_exists(a)
    clock[0]+=timedelta(minutes=1)
    assert m.cleanup_expired_sessions()==1 and not m.session_exists(a)


def test_validation_rollback():
    m = SessionManager()
    a = m.create_session()
    s = m.get_session(a)
    s.minimum_year = -1
    with pytest.raises(ValueError):
        m.update_session(s)
    assert m.get_session(a).minimum_year is None
