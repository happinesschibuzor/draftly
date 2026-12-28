"""Draftly FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401
from app.api.routes import auth, document
from app.core.config import settings
from app.core.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""

    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A lightweight collaborative document workspace.",
    lifespan=lifespan,
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(document.router, prefix="/api/v1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    """Application welcome endpoint."""

    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running",
    }


@app.get("/api/v1/health", tags=["System"])
def health_check() -> dict[str, str]:
    """Check application availability."""

    return {
        "status": "healthy",
        "application": settings.app_name,
    }
