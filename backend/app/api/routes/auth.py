"""Registration and login endpoints."""

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()

    existing = db.query(User).filter(User.email == email).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    user = User(
        id=str(uuid4()),
        email=email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return TokenResponse(
        access_token=create_access_token(user.id),
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()

    password_matches = bool(
        user and verify_password(payload.password, user.hashed_password)
    )

    database_url = db.get_bind().url

    diagnostic = {
        "email": email,
        "user_found": bool(user),
        "password_matches": password_matches,
        "is_active": user.is_active if user else None,
        "database_driver": db.get_bind().dialect.name,
        "database_host": database_url.host,
        "database_name": database_url.database,
    }

    if db.get_bind().dialect.name == "postgresql":
        database_identity = (
            db.execute(
                text(
                    """
                SELECT
                    current_user AS database_user,
                    current_schema() AS current_schema,
                    current_database() AS current_database,
                    current_setting('search_path') AS search_path
                """
                )
            )
            .mappings()
            .one()
        )

        diagnostic["database_identity"] = dict(database_identity)

    print("LOGIN_DIAGNOSTIC:", diagnostic)

    if not user or not password_matches:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive")

    return TokenResponse(
        access_token=create_access_token(user.id),
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)):
    return user
