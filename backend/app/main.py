"""
Main FastAPI application entry point for:
AI-Powered Construction Management and Intelligence System
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Allow importing top-level `ai_engine` package alongside `app`
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import UPLOADS_DIR, settings
from app.database import ACTIVE_DB_ENGINE, SessionLocal, init_db
from app.routes import ai, auth, dashboard, documents, materials, projects, reports, workers
from app.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database schema and seed academic demo data on startup."""
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Backend REST API powering Construction Management, AI Image Diagnostics, "
        "Document Intelligence, Deterministic Cost Estimation, Delay Prediction, "
        "Gemini AI Assistant, and ReportLab PDF generation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for React Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded construction site images for preview
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# Register API routers under /api
app.include_router(auth.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(materials.router, prefix="/api")
app.include_router(workers.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(reports.router, prefix="/api")


@app.get("/", tags=["Health"])
def root():
    return {
        "application": settings.APP_NAME,
        "status": "running",
        "docs_url": "/docs",
        "database_engine": ACTIVE_DB_ENGINE,
        "gemini_configured": settings.gemini_configured,
    }


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "database_engine": ACTIVE_DB_ENGINE,
        "gemini_configured": settings.gemini_configured,
    }
