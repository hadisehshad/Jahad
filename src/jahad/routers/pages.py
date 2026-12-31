from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from jahad.core.csrf import verify_csrf
from jahad.models.order import OrderStatus
from jahad.routers.order import OrderId
from jahad.schemas.order import OrderCreate, OrderReplace
from jahad.services.auth import current_user
from jahad.services.book import BookServiceDep
from jahad.services.order import ServiceDep
from jahad.services.user import UserServiceDep

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse,
                   dependencies=[Depends(verify_csrf), Depends(current_user)])
templates = Jinja2Templates(directory=Path(__file__).parents[1] / "templates")


STATUS_LABELS = {"pending": "در انتظار", "paid": "پرداخت‌شده", "shipped": "ارسال‌شده", "cancelled": "لغوشده"}
templates.env.globals["status_labels"] = STATUS_LABELS
ERROR_MESSAGES = {
    "string_too_short": "مقدار خیلی کوتاه است",
    "string_too_long": "مقدار خیلی طولانی است",
    "string_pattern_mismatch": "قالب مقدار درست نیست",
    "greater_than": "مقدار باید بزرگ‌تر از صفر باشد",
    "less_than_equal": "مقدار بیش از حد مجاز است",
    "int_parsing": "یک عدد صحیح وارد کنید",
    "decimal_parsing": "یک عدد وارد کنید",
    "decimal_max_places": "حداکثر دو رقم اعشار مجاز است",
}


def field_errors(error: ValidationError | None) -> dict[str, str]:
    if error is None:
        return {}
    return {str(e["loc"][0]): ERROR_MESSAGES.get(e["type"], "مقدار نامعتبر است") for e in error.errors()}


def order_form(
    user_id: Annotated[str, Form()] = "",
    book_id: Annotated[str, Form()] = "",
    quantity: Annotated[str, Form()] = "",
    status: Annotated[str, Form()] = "",
) -> dict[str, str]:
    return {
        "user_id": user_id,
        "book_id": book_id,
        "quantity": quantity,
        "status": status,
    }


FormData = Annotated[dict[str, str], Depends(order_form)]


def render(request: Request, name: str, status_code: int = 200, **context: Any):
    return templates.TemplateResponse(request, name, context, status_code=status_code)


def render_form(request: Request, users: Any, books: Any, values: Any, order_id: int | None = None,
                error: ValidationError | None = None):
    errors = field_errors(error)
    return render(
        request, "orders/form.html", 422 if error else 200,
        values=values, order_id=order_id, errors=errors, statuses=list(OrderStatus),
        users=users.list() if request.state.user.is_admin else [], books=books.list(),
    )


def redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


@router.get("/")
def dashboard(request: Request, service: ServiceDep):
    return render(request, "dashboard.html", stats=service.stats(), orders=service.list(limit=5))


@router.get("/web/orders")
def order_list(request: Request, service: ServiceDep):
    return render(request, "orders/list.html", orders=service.list())


@router.get("/web/orders/new")
def new_order(request: Request, users: UserServiceDep, books: BookServiceDep):
    return render_form(request, users, books, {"status": OrderStatus.PENDING})


@router.post("/web/orders/new")
def create_order(request: Request, form: FormData, service: ServiceDep,
                 users: UserServiceDep, books: BookServiceDep):
    if not request.state.user.is_admin:
        form = {**form, "user_id": str(request.state.user.id), "status": "pending"}
    try:
        data = OrderCreate.model_validate(form)
    except ValidationError as error:
        return render_form(request, users, books, form, error=error)
    service.create(data)
    return redirect("/web/orders")


@router.get("/web/orders/{order_id}")
def order_detail(request: Request, order_id: OrderId, service: ServiceDep):
    return render(request, "orders/detail.html", order=service.get(order_id))


@router.get("/web/orders/{order_id}/edit")
def edit_order(request: Request, order_id: OrderId, service: ServiceDep,
               users: UserServiceDep, books: BookServiceDep):
    return render_form(request, users, books, service.get(order_id), order_id)


@router.post("/web/orders/{order_id}/edit")
def save_order(request: Request, order_id: OrderId, form: FormData, service: ServiceDep,
               users: UserServiceDep, books: BookServiceDep):
    if not request.state.user.is_admin:
        order = service.get(order_id)
        form = {**form, "user_id": str(order.user_id), "status": order.status.value}
    try:
        data = OrderReplace.model_validate(form)
    except ValidationError as error:
        return render_form(request, users, books, form, order_id, error)
    service.replace(order_id, data)
    return redirect(f"/web/orders/{order_id}")


@router.post("/web/orders/{order_id}/delete")
def delete_order(order_id: OrderId, service: ServiceDep):
    service.delete(order_id)
    return redirect("/web/orders")
