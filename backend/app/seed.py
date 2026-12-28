"""Create or reset demo accounts for assessment reviewers."""

from uuid import uuid4

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.user import User

DEMO_PASSWORD = "DraftlyDemo123!"

DEMO_ACCOUNTS = [
    ("owner@draftly.demo", "Alex Morgan"),
    ("editor@draftly.demo", "Jamie Chen"),
    ("viewer@draftly.demo", "Taylor Reed"),
]


def seed_demo_users() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        for email, name in DEMO_ACCOUNTS:
            user = db.query(User).filter(User.email == email).first()

            if user:
                user.hashed_password = hash_password(DEMO_PASSWORD)
                user.full_name = name
                print(f"Reset password: {email}")
            else:
                db.add(
                    User(
                        id=str(uuid4()),
                        email=email,
                        full_name=name,
                        hashed_password=hash_password(DEMO_PASSWORD),
                    )
                )
                print(f"Created account: {email}")

        db.commit()
        print("Demo accounts seeded successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_users()
