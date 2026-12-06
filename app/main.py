from fastapi import FastAPI

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models.task import Task  # noqa: F401 - required to register model metadata
from app.routes.tasks import router as tasks_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

app.include_router(tasks_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Return service health status."""
    return {
        "status": "healthy",
        "message": "Task Management API is running",
    }
