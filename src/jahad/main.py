import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from jahad.core.config import get_settings
from jahad.core.csrf import CsrfError, set_csrf_cookie
from jahad.routers import auth, auth_pages, book, catalog_pages, order, pages, user
from jahad.services.auth import ForbiddenError, NotAuthenticatedError
from jahad.services.base import InvalidReferenceError, NotFoundError

logger = logging.getLogger(__name__)

app = FastAPI(title=get_settings().app_name, version="1.0.0")
app.middleware("http")(set_csrf_cookie)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.include_router(auth.router)
app.include_router(auth_pages.router)
app.include_router(user.router)
app.include_router(book.router)
app.include_router(order.router)
app.include_router(pages.router)
app.include_router(catalog_pages.user_pages)
app.include_router(catalog_pages.book_pages)


WEB_MESSAGES = {
    403: "توکن امنیتی نامعتبر است. صفحه را تازه کنید و دوباره تلاش کنید.",
    404: "مورد درخواستی پیدا نشد",
    409: "داده تکراری است یا این رکورد در جای دیگری استفاده شده است",
    422: "داده‌ی ارسالی نامعتبر است",
    500: "خطای پایگاه داده رخ داد",
}


def error_response(request: Request, status_code: int, message: str):
    if request.url.path.startswith("/web") or request.url.path == "/":
        return pages.render(request, "error.html", status_code, message=WEB_MESSAGES[status_code])
    return JSONResponse({"detail": message}, status_code=status_code)


@app.exception_handler(NotAuthenticatedError)
def handle_not_authenticated(request: Request, _: NotAuthenticatedError):
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": "Not authenticated"}, 401, {"WWW-Authenticate": "Bearer"})
    return RedirectResponse("/login", status_code=303)


@app.exception_handler(ForbiddenError)
def handle_forbidden(request: Request, _: ForbiddenError):
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": "Not allowed"}, 403)
    return pages.render(request, "error.html", 403, message="شما به این بخش دسترسی ندارید")


@app.exception_handler(CsrfError)
def handle_csrf(request: Request, _: CsrfError):
    return error_response(request, 403, "Invalid CSRF token")


@app.exception_handler(NotFoundError)
def handle_not_found(request: Request, error: NotFoundError):
    return error_response(request, 404, str(error))


@app.exception_handler(InvalidReferenceError)
def handle_invalid_reference(request: Request, error: InvalidReferenceError):
    return error_response(request, 422, str(error))


@app.exception_handler(IntegrityError)
def handle_conflict(request: Request, _: IntegrityError):
    return error_response(request, 409, "Duplicate data, or the record is used by another record")


@app.exception_handler(SQLAlchemyError)
def handle_database_error(request: Request, error: SQLAlchemyError):
    logger.error("Database error", exc_info=error)
    return error_response(request, 500, "A database error occurred")


@app.get("/health", tags=["health"], summary="Liveness check")
def health() -> dict[str, str]:
    return {"status": "ok"}
