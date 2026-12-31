from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ValidationError

from jahad.core.csrf import verify_csrf
from jahad.routers.order import OrderId
from jahad.routers.pages import field_errors, redirect, render
from jahad.schemas.book import BookCreate, BookReplace
from jahad.schemas.user import UserCreate, UserReplace
from jahad.services.auth import CurrentUser, ForbiddenError
from jahad.services.book import BookServiceDep
from jahad.services.user import UserServiceDep


def catalog_router(kind: str, service_dep: Any, create: type[BaseModel], replace: type[BaseModel],
                   fields: dict[str, str], title: str, plural: str) -> APIRouter:
    base = f"/web/{kind}s"

    def guard(request: Request, user: CurrentUser) -> None:
        """Everyone may view the book list; everything else is for admins."""
        public = kind == "book" and request.method == "GET" and request.url.path == base
        if not public and not user.is_admin:
            raise ForbiddenError

    router = APIRouter(prefix=base, include_in_schema=False, default_response_class=HTMLResponse,
                       dependencies=[Depends(verify_csrf), Depends(guard)])

    def form_page(request: Request, values: Any, item_id: int | None = None,
                  error: ValidationError | None = None):
        errors = field_errors(error)
        return render(request, "catalog/form.html", 422 if error else 200, kind=kind, base=base,
                      fields=fields, title=title, values=values, item_id=item_id, errors=errors)

    async def read_form(request: Request) -> dict[str, Any]:
        form = await request.form()
        return {name: str(form.get(name, "")) for name in fields}

    @router.get("")
    def list_page(request: Request, service: service_dep):
        columns = {**fields, "created_by": "ثبت‌کننده"} if kind == "book" else fields
        return render(request, "catalog/list.html", kind=kind, base=base,
                      fields=columns, title=title, plural=plural, items=service.list())

    @router.get("/new")
    def new_page(request: Request):
        return form_page(request, {})

    @router.get("/{item_id}/edit")
    def edit_page(request: Request, item_id: OrderId, service: service_dep):
        return form_page(request, service.get(item_id), item_id)

    @router.post("/new")
    async def create_item(request: Request, service: service_dep):
        values = await read_form(request)
        extra = {"created_by": request.state.user.id} if kind == "book" else {}
        try:
            data = create.model_validate({**values, **extra})
        except ValidationError as error:
            return form_page(request, values, error=error)
        service.create(data)
        return redirect(base)

    @router.post("/{item_id}/edit")
    async def save_item(request: Request, item_id: OrderId, service: service_dep):
        values = await read_form(request)
        extra = {"created_by": service.get(item_id).created_by} if kind == "book" else {}
        try:
            data = replace.model_validate({**values, **extra})
        except ValidationError as error:
            return form_page(request, values, item_id, error)
        service.replace(item_id, data)
        return redirect(base)

    @router.post("/{item_id}/delete")
    def delete_item(item_id: OrderId, service: service_dep):
        service.delete(item_id)
        return redirect(base)

    return router


user_pages = catalog_router("user", UserServiceDep, UserCreate, UserReplace,
                            {"full_name": "نام کامل", "email": "ایمیل"}, "کاربر", "کاربران")
book_pages = catalog_router("book", BookServiceDep, BookCreate, BookReplace,
                            {"title": "عنوان", "author": "نویسنده", "publication_year": "سال انتشار",
                             "price": "قیمت"}, "کتاب", "کتاب‌ها")
