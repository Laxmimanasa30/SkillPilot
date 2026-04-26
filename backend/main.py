"""FastAPI entry point for the SkillPilot backend.

Run with:

    uvicorn backend.main:app --reload --port 8000

or, from inside the ``backend`` directory:

    uvicorn main:app --reload --port 8000
"""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router
from app.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s :: %(message)s")
log = logging.getLogger("skillpilot")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="SkillPilot API",
        version="0.1.0",
        description=(
            "AI-powered skill assessment & personalized learning plan agent. "
            "Hybrid pipeline: deterministic skill normalization + lightweight "
            "embeddings + optional LLM enrichment."
        ),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router, prefix="/api")
    log.info(
        "SkillPilot ready • provider=%s demo_mode=%s",
        settings.effective_provider,
        settings.is_demo_mode,
    )

    @app.get("/", tags=["meta"])
    def root() -> dict:
        return {
            "name": "SkillPilot API",
            "version": "0.1.0",
            "docs": "/docs",
            "demo_mode": settings.is_demo_mode,
            "provider": settings.effective_provider,
        }

    return app


app = create_app()


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    settings = get_settings()
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
