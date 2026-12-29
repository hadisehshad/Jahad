from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.models.user import User
from jahad.repositories.base import CrudRepository
from jahad.services.base import CrudService


class UserService(CrudService):
    references = {}


def get_user_service(session: Annotated[Session, Depends(get_db)]) -> UserService:
    return UserService(CrudRepository(session, User))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
