from fastapi import FastAPI

from app.api.v1.health import router as health_router
from app.api.v1.organizations import router as organizations_router
from app.api.v1.endpoints.projects import router as projects_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API REST para la gestión de proyectos y tareas.",
)


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "documentation": "/docs",
    }


app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["health"],
)


app.include_router(
    organizations_router,
    prefix="/api/v1",
    tags=["Organizations"],
)

app.include_router(
    projects_router,
    prefix="/api/v1",
    tags=["Projects"],
)