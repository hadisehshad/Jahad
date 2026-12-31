"""Create a user or set the password of an existing one.

Usage: python -m jahad.create_user EMAIL [--admin]
"""
import sys
from getpass import getpass

from sqlalchemy import select

from jahad.core.database import SessionLocal
from jahad.core.security import hash_password
from jahad.models.user import User
from jahad.schemas.user import UserRegister


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    email = sys.argv[1].strip().lower()
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        name = user.full_name if user else input("Full name: ")
        data = UserRegister(full_name=name, email=email, password=getpass("Password (min 8): "))
        if user is None:
            user = User(full_name=data.full_name, email=data.email)
            session.add(user)
        user.password_hash = hash_password(data.password)
        if "--admin" in sys.argv:
            user.role = "admin"
        session.commit()
    print(f"Saved {email}")


if __name__ == "__main__":
    main()
