"""Safe errors avoid returning exception bodies and submitted values."""
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from backend.schemas.responses import Failure


class Problem(Exception):
    def __init__(self,status,code,message):
        self.status,self.code,self.message = status,code,message


def failure(request,status,code,message):
    body = Failure(error_code=code,message=message,request_id=request.state.request_id)
    return JSONResponse(body.model_dump(),status_code=status,
                        headers={"X-Request-ID":request.state.request_id})


def install(app):
    @app.exception_handler(Problem)
    async def problem(request,exc):
        return failure(request,exc.status,exc.code,exc.message)

    @app.exception_handler(RequestValidationError)
    async def invalid(request,exc):
        return failure(request,422,"INVALID_REQUEST","Check the request fields, limits and values.")

    @app.exception_handler(HTTPException)
    async def http(request,exc):
        return failure(request,exc.status_code,"HTTP_ERROR","Resource or method unavailable.")
