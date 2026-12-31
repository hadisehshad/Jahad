from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.core.security import create_token
from jahad.schemas.user import Token, UserRead, UserRegister
from jahad.services.auth import CurrentUser, NotAuthenticatedError, authenticate, register

router = APIRouter(prefix="/api/auth", tags=["auth"])
SessionDep = Annotated[Session, Depends(get_db)]


@router.post("/register", response_model=UserRead, status_code=201)
def register_user(data: UserRegister, session: SessionDep):
    return register(session, data)


@router.post("/token", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    user = authenticate(session, form.username, form.password)
    if user is None:
        raise NotAuthenticatedError
    return Token(access_token=create_token(user.id))


@router.get("/me", response_model=UserRead)
def me(user: CurrentUser):
    return user
