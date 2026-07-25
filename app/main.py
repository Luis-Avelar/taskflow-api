from fastapi import FastAPI

from app.api.v1.health import router as health_router


app = FastAPI(
    title="TaskFlow API",
    version="0.1.0",
    description="API REST para la gestión de proyectos y tareas.",
)


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "name": "TaskFlow API",
        "version": "0.1.0",
        "documentation": "/docs",
    }


app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["health"],
)
