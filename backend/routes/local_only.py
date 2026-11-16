"""Keeps other websites away from this app. It holds personal data, so it answers only
requests that come from its own page on this computer, or from its own browser extension."""
from starlette.responses import JSONResponse

from config.settings import get_settings

LOCAL_NAMES = ("127.0.0.1", "localhost")


async def local_only(request, call_next):
    host = (request.headers.get("host") or "").rsplit(":", 1)[0]
    origin = request.headers.get("origin")
    scheme, _, rest = (origin or "").partition("://")
    origin_host = rest.rsplit(":", 1)[0]
    if scheme == "chrome-extension":  # another extension could otherwise read everything saved here
        allowed = rest in get_settings().extension_ids
    else:
        allowed = origin is None or origin_host in LOCAL_NAMES
    if host not in LOCAL_NAMES or not allowed:
        return JSONResponse({"detail": "This app only answers its own page on this computer."}, status_code=403)
    return await call_next(request)
