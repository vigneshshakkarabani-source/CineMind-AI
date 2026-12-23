"""Log route templates and sanitized trace locations only."""
import asyncio
import logging
import traceback
from time import monotonic
from uuid import uuid4
from .error_handler import failure

log = logging.getLogger("cinemind")


def diagnostic(exc,request_id):
    log.error("%s %s %s",request_id,type(exc).__name__,
              [(f.filename,f.lineno,f.name) for f in traceback.extract_tb(exc.__traceback__)])


async def guard(request,call_next):
    rid = request.state.request_id = uuid4().hex
    budget = request.app.state.config.request_timeout
    limit = request.app.state.config.requests_per_minute
    if limit:
        window = int(monotonic()//60)
        state = request.app.state
        if getattr(state,"minute",None)!=window:
            state.minute,state.counts = window,{}
        ip = request.client.host if request.client else "unknown"
        state.counts[ip] = state.counts.get(ip,0)+1
        if state.counts[ip]>limit:
            return failure(request,429,"RATE_LIMIT","Please wait a minute before retrying.")
    request.state.deadline = monotonic()+budget
    try:
        async with asyncio.timeout(budget):
            if request.method=="POST":
                body = bytearray()
                async for chunk in request.stream():
                    if len(body)+len(chunk)>65536:
                        return failure(request,413,"BODY_LIMIT","Request exceeds 64 KiB.")
                    body.extend(chunk)
                request._body = bytes(body)
            response = await call_next(request)
    except asyncio.TimeoutError:
        return failure(request,504,"TIMEOUT","Request timed out. Please try again.")
    except Exception as exc:
        diagnostic(exc,rid)
        return failure(request,500,"INTERNAL_ERROR","The request could not be completed.")
    response.headers["X-Request-ID"] = rid
    response.headers["Cache-Control"] = "no-store"
    log.debug("%s %s %s",rid,getattr(request.scope.get("route"),"path","unknown"),response.status_code)
    return response
