from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from jahad.models.order import OrderStatus
from jahad.routers.order import OrderId
from jahad.schemas.order import OrderCreate, OrderReplace
from jahad.services.order import ServiceDep

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse)
templates = Jinja2Templates(directory=Path(__file__).parents[1] / "templates")


def order_form(
    customer_name: Annotated[str, Form()] = "",
    product_name: Annotated[str, Form()] = "",
    quantity: Annotated[str, Form()] = "",
    unit_price: Annotated[str, Form()] = "",
    status: Annotated[str, Form()] = "",
) -> dict[str, str]:
    return {
        "customer_name": customer_name,
        "product_name": product_name,
        "quantity": quantity,
        "unit_price": unit_price,
        "status": status,
    }


FormData = Annotated[dict[str, str], Depends(order_form)]


def render(request: Request, name: str, status_code: int = 200, **context: Any):
    return templates.TemplateResponse(request, name, context, status_code=status_code)


def render_form(request: Request, values: Any, order_id: int | None = None,
                error: ValidationError | None = None):
    errors = {str(e["loc"][0]): e["msg"] for e in error.errors()} if error else {}
    return render(
        request, "orders/form.html", 422 if error else 200,
        values=values, order_id=order_id, errors=errors, statuses=list(OrderStatus),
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
def new_order(request: Request):
    return render_form(request, {"status": OrderStatus.PENDING})


@router.post("/web/orders/new")
def create_order(request: Request, form: FormData, service: ServiceDep):
    try:
        data = OrderCreate.model_validate(form)
    except ValidationError as error:
        return render_form(request, form, error=error)
    service.create(data)
    return redirect("/web/orders")


@router.get("/web/orders/{order_id}")
def order_detail(request: Request, order_id: OrderId, service: ServiceDep):
    return render(request, "orders/detail.html", order=service.get(order_id))


@router.get("/web/orders/{order_id}/edit")
def edit_order(request: Request, order_id: OrderId, service: ServiceDep):
    return render_form(request, service.get(order_id), order_id)


@router.post("/web/orders/{order_id}/edit")
def save_order(request: Request, order_id: OrderId, form: FormData, service: ServiceDep):
    try:
        data = OrderReplace.model_validate(form)
    except ValidationError as error:
        return render_form(request, form, order_id, error)
    service.replace(order_id, data)
    return redirect(f"/web/orders/{order_id}")


@router.post("/web/orders/{order_id}/delete")
def delete_order(order_id: OrderId, service: ServiceDep):
    service.delete(order_id)
    return redirect("/web/orders")
