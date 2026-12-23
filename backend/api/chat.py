from fastapi import APIRouter,Request
from backend.dependencies import AppService
from backend.schemas.requests import Chat
from backend.schemas.responses import Answer

router = APIRouter()


@router.post("/chat")
def chat(body:Chat,request:Request,service:AppService) -> Answer:
    return service.turn(body,request.state.deadline)
