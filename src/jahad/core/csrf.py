import secrets

from fastapi import Request

COOKIE_NAME = "csrftoken"


class CsrfError(Exception):
    pass


async def set_csrf_cookie(request: Request, call_next):
    token = request.cookies.get(COOKIE_NAME)
    request.state.csrf_token = token or secrets.token_urlsafe(32)
    response = await call_next(request)
    if not token and not request.url.path.startswith("/api"):
        response.set_cookie(
            COOKIE_NAME, request.state.csrf_token, httponly=True,
            samesite="strict", secure=request.url.scheme == "https",
        )
    return response


async def verify_csrf(request: Request) -> None:
    if request.method != "POST":
        return
    cookie = request.cookies.get(COOKIE_NAME, "")
    sent = str((await request.form()).get("csrf_token", ""))
    if not cookie or not secrets.compare_digest(cookie.encode(), sent.encode()):
        raise CsrfError
