from unittest.mock import Mock,patch
import httpx
import pytest
from src.llm.provider_factory import create_provider
from src.utils.config import Settings
from src.conversation.conversation_manager import ConversationManager


def test_unavailable(assistant):
    assert not create_provider("openai",Settings()).health_check()
    o = create_provider("ollama",Settings(ollama_model="test"))
    with patch("httpx.get",side_effect=httpx.ConnectError("offline")):
        assert not o.health_check()
    manager = ConversationManager(assistant.engine,provider="openai",settings=Settings())
    r = manager.chat(manager.start_session(),"Recommend movies")
    assert r.warnings and r.provider_used=="rule_based" and r.recommendations


@pytest.mark.parametrize("raw",["bad json",'{"intents":["bad"]}',
    '{"intents":["recommend_movies"],"movieId":999999}',
    '{"intents":["recommend_movies"],"references":[{"title":"Inception"}]}',
    '{"intents":["reset_session"]}',httpx.ReadTimeout("offline")])
def test_failed_provider(assistant,raw):
    provider = create_provider("ollama",Settings(ollama_model="test",llm_max_retries=1))
    provider.request = Mock(side_effect=raw) if isinstance(raw,Exception) else Mock(return_value=raw)
    m = ConversationManager(assistant.engine,provider=provider,settings=Settings())
    s = m.start_session()
    m.chat(s,"Action movies")
    old = m.sessions.get_session(s)
    r = m.chat(s,"Find me something cozy")
    assert r.needs_clarification and r.warnings and r.provider_used=="rule_based"
    assert old==m.sessions.get_session(s)
    if isinstance(raw,Exception):
        assert provider.request.call_count==2


def test_mock_openai(assistant):
    settings = Settings(openai_model="mock",openai_api_key="fixture")
    m = ConversationManager(assistant.engine,provider="openai",settings=settings)
    sid = m.start_session()
    with patch("src.llm.openai_provider.OpenAI") as client:
        call = client.return_value.__enter__.return_value.chat.completions.create
        message = Mock()
        message.message.content = '{"intents":["recommend_similar"],"references":[{"title":"Inception"}]}'
        call.return_value.choices = [message]
        r = m.chat(sid,"Something reminiscent of Inception")
        assert r.provider_used=="openai" and r.active_preferences["seed_movie_ids"]==[79132]
        assert len(call.call_args.kwargs["messages"])==2
