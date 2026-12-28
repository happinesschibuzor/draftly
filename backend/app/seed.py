"""Create demo accounts for assessment reviewers."""

from uuid import uuid4

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.user import User


def seed_demo_users() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    accounts = [
        ("owner@draftly.demo", "Alex Morgan"),
        ("editor@draftly.demo", "Jamie Chen"),
        ("viewer@draftly.demo", "Taylor Reed"),
    ]

    try:
        for email, name in accounts:
            existing = db.query(User).filter(User.email == email).first()
            if not existing:
                db.add(
                    User(
                        id=str(uuid4()),
                        email=email,
                        full_name=name,
                        hashed_password=hash_password("DraftlyDemo123!"),
                    )
                )
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_users()
