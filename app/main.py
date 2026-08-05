"""
FastAPI Main Application Entrypoint.

Handles application creation, router inclusion, middleware registration,
custom exception handling, and lifespan events.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_v1_router
from app.core.config import settings
from app.core.exceptions import TrendlyException
from app.core.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup and shutdown lifespan context manager."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION} [{settings.ENVIRONMENT}]")
    if settings.GEMINI_API_KEY:
        try:
            from app.services.policy_service import index_policy_document
            count = index_policy_document()
            logger.info(f"Policy RAG ready: indexed {count} policy chunks into collection '{settings.QDRANT_COLLECTION_NAME}'")
        except Exception as e:
            logger.warning(f"Startup policy indexing notice: {str(e)}")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Agentic AI Customer Support Assistant for Trendly Fashion E-commerce",
    lifespan=lifespan,
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global Exception Handler for Domain Exceptions
@app.exception_handler(TrendlyException)
async def trendly_exception_handler(request: Request, exc: TrendlyException) -> JSONResponse:
    """Global handler for domain-level TrendlyException errors."""
    logger.error(f"Domain Exception [{exc.code}]: {exc.message} - Details: {exc.details}")
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Include API v1 Router
app.include_router(api_v1_router, prefix="/api/v1")


# Root Endpoint
@app.get("/")
async def root(request: Request):
    """Root endpoint returning HTML UI for browsers or JSON welcome message for API requests."""
    accept = request.headers.get("accept", "")
    if "text/html" in accept and os.path.exists("frontend/index.html"):
        return FileResponse("frontend/index.html")
    return {"message": "Trendly AI Support Assistant API"}


# Mount Static Files for Chat UI assets
if os.path.exists("frontend"):
    app.mount("/css", StaticFiles(directory="frontend/css"), name="css")
    app.mount("/js", StaticFiles(directory="frontend/js"), name="js")
