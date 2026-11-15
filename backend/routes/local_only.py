"""Keeps other websites away from this app. It holds personal data, so it answers only
requests that come from its own page on this computer."""
from starlette.responses import JSONResponse

LOCAL_NAMES = ("127.0.0.1", "localhost")


async def local_only(request, call_next):
    host = (request.headers.get("host") or "").rsplit(":", 1)[0]
    origin = request.headers.get("origin")
    origin_host = origin.split("://", 1)[-1].rsplit(":", 1)[0] if origin else None
    if host not in LOCAL_NAMES or (origin is not None and origin_host not in LOCAL_NAMES):
        return JSONResponse({"detail": "This app only answers its own page on this computer."}, status_code=403)
    return await call_next(request)
