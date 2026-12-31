from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.core.security import hash_password, read_token, verify_password
from jahad.models.user import User
from jahad.schemas.user import UserRegister

SESSION_COOKIE = "session"
bearer = OAuth2PasswordBearer(tokenUrl="/api/auth/token", auto_error=False)


class NotAuthenticatedError(Exception):
    pass


class ForbiddenError(Exception):
    pass


def current_user(
    request: Request,
    session: Annotated[Session, Depends(get_db)],
    token: Annotated[str | None, Depends(bearer)],
) -> User:
    # The API accepts only bearer tokens and the web pages only the cookie.
    if not request.url.path.startswith("/api"):
        token = request.cookies.get(SESSION_COOKIE)
    user_id = read_token(token) if token else None
    user = session.get(User, user_id) if user_id else None
    if user is None:
        raise NotAuthenticatedError
    request.state.user = user
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_admin(user: CurrentUser) -> None:
    if not user.is_admin:
        raise ForbiddenError


def authenticate(session: Session, email: str, password: str) -> User | None:
    user = session.scalar(select(User).where(User.email == email.strip().lower()))
    valid = verify_password(password, user.password_hash if user else None)
    return user if valid else None


def register(session: Session, data: UserRegister) -> User:
    user = User(full_name=data.full_name, email=data.email,
                password_hash=hash_password(data.password))
    session.add(user)
    session.commit()
    return user
