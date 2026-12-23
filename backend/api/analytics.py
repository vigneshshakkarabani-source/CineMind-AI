from fastapi import APIRouter
from backend.dependencies import AppService
from backend.schemas.responses import Analytics,Models

router = APIRouter()


@router.get("/analytics")
def analytics(service:AppService) -> Analytics:
    return service.catalog.analytics


@router.get("/models")
def models(service:AppService) -> Models:
    return service.catalog.models
