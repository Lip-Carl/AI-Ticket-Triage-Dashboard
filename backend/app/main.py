from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analytics, prompts, tickets, triage
from app.config import get_settings
from app.database import SessionLocal, init_db
from app.repositories.prompts import ensure_default_prompt


def create_app(init_database: bool = True) -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if init_database:
            init_db()
            with SessionLocal() as db:
                ensure_default_prompt(db)
        yield

    app = FastAPI(
        title="AI Ticket Triage Dashboard API",
        version="1.0.0",
        description="Internal operations API for AI-assisted support ticket triage.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "PUT"],
        allow_headers=["Content-Type", "Authorization", "X-Demo-Role"],
    )

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(tickets.router, prefix="/api")
    app.include_router(triage.router, prefix="/api")
    app.include_router(analytics.router, prefix="/api")
    app.include_router(prompts.router, prefix="/api")
    return app


app = create_app()
