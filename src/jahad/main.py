import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError

from jahad.core.config import get_settings
from jahad.routers import order, pages
from jahad.services.order import OrderNotFoundError

logger = logging.getLogger(__name__)

app = FastAPI(title=get_settings().app_name, version="1.0.0")
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.include_router(order.router)
app.include_router(pages.router)


def error_response(request: Request, status_code: int, message: str):
    if request.url.path.startswith("/web") or request.url.path == "/":
        return pages.render(request, "error.html", status_code, message=message)
    return JSONResponse({"detail": message}, status_code=status_code)


@app.exception_handler(OrderNotFoundError)
def handle_not_found(request: Request, _: OrderNotFoundError):
    return error_response(request, 404, "Order not found")


@app.exception_handler(SQLAlchemyError)
def handle_database_error(request: Request, error: SQLAlchemyError):
    logger.error("Database error", exc_info=error)
    return error_response(request, 500, "A database error occurred")


@app.get("/health", tags=["health"], summary="Liveness check")
def health() -> dict[str, str]:
    return {"status": "ok"}
