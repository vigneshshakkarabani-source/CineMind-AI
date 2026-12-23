from fastapi import APIRouter,Request,Response
from backend.config import VERSION
from backend.schemas.responses import Health

router = APIRouter()


@router.get("/health")
def health(request:Request,response:Response) -> Health:
    state = request.app.state
    service = state.service
    if not service:
        response.status_code = 503
    selected = service.manager.engine.selection if service else {}
    return Health(status="ready" if service else "unavailable",version=VERSION,
        app_name=state.config.app_name,model_ready=bool(service),catalog_ready=bool(service),
        active_model=selected.get("model"),conversation_provider=state.provider,
        offline_fallback=bool(service),catalog_version=selected.get("catalog_version"))
