"""Single-worker local API. Sync handlers run in FastAPI's thread pool."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import Config,VERSION
from backend.middleware.error_handler import install
from backend.middleware.request_logging import guard,diagnostic
from backend.schemas.responses import Failure
from backend.services.movie_service import Catalog
from backend.services.conversation_service import Service
from backend.api import health,sessions,recommendations,feedback,chat,movies,analytics
from src.conversation.conversation_manager import ConversationManager
from src.utils.logging_utils import configure


@asynccontextmanager
async def lifespan(app):
    configure()
    app.state.service = None
    app.state.provider = "unavailable"
    try:
        from src.recommendation.engine import RecommendationEngine
        from src.evaluation.final_training import STORE
        m = ConversationManager(engine=RecommendationEngine(final=(STORE/"model_manifest.json").exists()))
        if not m.parser.local.health_check():
            raise ValueError("Offline parser unavailable")
        provider = m.parser.provider
        app.state.provider = provider.name if provider.health_check() else "rule_based (fallback)"
        if app.state.provider.endswith("(fallback)"):
            m.parser.provider = m.parser.local
        app.state.service = Service(m,Catalog(m))
    except Exception as exc:
        diagnostic(exc,"startup")
    yield
    app.state.service = None


def create_app():
    config = Config()
    app = FastAPI(title=config.app_name+" API",version=VERSION,lifespan=lifespan,
        responses={k:{"model":Failure} for k in (404,409,422,500,504)})
    app.state.config = config
    @app.get("/",include_in_schema=False)
    def root():
        return {"service":config.app_name,"docs":"/docs","health":"/health"}
    install(app)
    app.middleware("http")(guard)
    if config.cors_origins:
        app.add_middleware(CORSMiddleware,allow_origins=config.cors_origins.split(","),
                           allow_methods=["GET","POST"],allow_headers=["Content-Type"])
    for module in (health,sessions,recommendations,chat,feedback,movies,analytics):
        app.include_router(module.router)
    return app


app = create_app()
