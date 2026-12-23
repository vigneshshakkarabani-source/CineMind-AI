from streamlit.testing.v1 import AppTest
from run_app import servers,test_config as isolated
from src.utils.model_utils import ROOT


def test_navigation_and_recovery(monkeypatch):
    config = isolated()
    monkeypatch.setenv("BACKEND_URL",config.api_url)
    from frontend import config as public
    monkeypatch.setattr(public,"CONFIG",config)
    app = AppTest.from_file(str(ROOT/"frontend/app.py"),default_timeout=45)
    app.run()
    assert not app.exception and app.error
    with servers(config,frontend=False,offline=True):
        app.button[0].click().run()
        assert not app.exception and not app.error
        original = app.session_state["current"]["session_id"]
        for name in ["Discover","AI Movie Assistant","My Recommendations","My Favorites","Model Analytics","About","Home"]:
            next(b for b in app.button if b.label==name).click().run()
            assert not app.exception and app.session_state["page"]==name
            assert app.session_state["current"]["session_id"]==original
        next(b for b in app.button if b.label=="Get Recommendations").click().run()
        assert app.session_state["current"]["count"]==10
        assert not app.exception
