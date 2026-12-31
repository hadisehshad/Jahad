from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from jahad.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(10), default="user", server_default="user")

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"
