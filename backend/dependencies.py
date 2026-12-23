from typing import Annotated
from fastapi import Depends,Request
from backend.services.conversation_service import Service
from backend.middleware.error_handler import Problem


def current(request:Request):
    if not request.app.state.service:
        raise Problem(503,"NOT_READY","Check saved model artifacts and the server configuration.")
    return request.app.state.service


AppService = Annotated[Service,Depends(current)]
