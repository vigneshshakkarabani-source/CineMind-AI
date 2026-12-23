from fastapi import APIRouter,Request
from backend.dependencies import AppService
from backend.schemas.requests import Feedback
from backend.schemas.responses import Answer

router = APIRouter()


@router.post("/feedback")
def feedback(body:Feedback,request:Request,service:AppService) -> Answer:
    return service.turn(body,request.state.deadline)
