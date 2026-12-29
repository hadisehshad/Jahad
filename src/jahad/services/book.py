from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from jahad.core.database import get_db
from jahad.models.book import Book
from jahad.models.user import User
from jahad.repositories.base import CrudRepository
from jahad.services.base import CrudService


class BookService(CrudService):
    references = {"created_by": User}


def get_book_service(session: Annotated[Session, Depends(get_db)]) -> BookService:
    return BookService(CrudRepository(session, Book))


BookServiceDep = Annotated[BookService, Depends(get_book_service)]
