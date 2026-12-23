from fastapi import APIRouter
from backend.dependencies import AppService
from backend.schemas.requests import Create,Session
from backend.schemas.responses import Snapshot
from backend.middleware.error_handler import Problem

router = APIRouter()


@router.post("/session",status_code=201)
def create(body:Create,service:AppService) -> Snapshot:
    if body.user_id is not None and body.user_id not in service.catalog.users:
        raise Problem(404,"UNKNOWN_USER","Choose a listed demonstration profile.")
    sid = service.manager.start_session(body.user_id)
    return service.describe(service.state(sid))


@router.get("/session/{session_id}")
def session(session_id:str,service:AppService) -> Snapshot:
    return service.describe(service.state(session_id))


@router.post("/reset")
def reset(body:Session,service:AppService) -> Snapshot:
    service.state(body.session_id)
    return service.describe(service.manager.reset_session(body.session_id))
