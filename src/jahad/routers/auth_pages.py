from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from pydantic import ValidationError

from jahad.core.csrf import verify_csrf
from jahad.core.security import TOKEN_HOURS, create_token
from jahad.routers.auth import SessionDep
from jahad.routers.pages import field_errors, redirect, render
from jahad.schemas.user import UserRegister
from jahad.services.auth import SESSION_COOKIE, authenticate, register

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse,
                   dependencies=[Depends(verify_csrf)])


def sign_in(request: Request, user_id: int):
    response = redirect("/")
    response.set_cookie(SESSION_COOKIE, create_token(user_id), max_age=TOKEN_HOURS * 3600,
                        httponly=True, samesite="lax", secure=request.url.scheme == "https")
    return response


@router.get("/login")
def login_page(request: Request):
    return render(request, "login.html", errors={}, values={})


@router.post("/login")
async def login(request: Request, session: SessionDep):
    form = await request.form()
    email = str(form.get("email", ""))
    user = authenticate(session, email, str(form.get("password", "")))
    if user is None:
        return render(request, "login.html", 401, values={"email": email},
                      errors={"form": "ایمیل یا رمز عبور نادرست است"})
    return sign_in(request, user.id)


@router.get("/register")
def register_page(request: Request):
    return render(request, "register.html", errors={}, values={})


@router.post("/register")
async def register_submit(request: Request, session: SessionDep):
    form = await request.form()
    values = {name: str(form.get(name, "")) for name in ("full_name", "email", "password")}
    try:
        data = UserRegister.model_validate(values)
    except ValidationError as error:
        return render(request, "register.html", 422, values=values, errors=field_errors(error))
    return sign_in(request, register(session, data).id)


@router.post("/logout")
def logout():
    response = redirect("/login")
    response.delete_cookie(SESSION_COOKIE)
    return response
