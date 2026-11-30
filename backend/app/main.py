from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import Settings, load_settings
from app.db.database import init_db
from app.errors import register_handlers
from app.routers import compare, datasets, health, indicators, models, population, predictions, regions


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    init_db(settings.database_path)
    app = FastAPI(title="Population Analytics API", version="0.2.0")
    app.state.settings = settings
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["GET", "POST"],
                       allow_headers=["Content-Type", "X-API-Key"])
    register_handlers(app)
    for r in (health, regions, population, compare, indicators, datasets, models, predictions):
        app.include_router(r.router, prefix="/api")
    return app


app = create_app()
