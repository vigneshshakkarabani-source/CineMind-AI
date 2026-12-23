from fastapi import APIRouter,Request
from backend.dependencies import AppService
from backend.schemas.requests import Recommend
from backend.schemas.responses import Answer

router = APIRouter()


@router.post("/recommend")
def recommend(body:Recommend,request:Request,service:AppService) -> Answer:
    return service.turn(body,request.state.deadline)
