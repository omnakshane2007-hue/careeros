"""
CareerOS — FastAPI Main Application
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.config import get_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title="CareerOS API",
    description="Agentic AI Career Guidance System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    logger.info("🚀 CareerOS API starting up...")
    logger.info(f"   LLM Provider: {settings.llm_provider}")
    logger.info(f"   Groq Fallback: {settings.enable_groq_fallback}")
    logger.info(f"   Gemini Key: {'configured' if settings.gemini_api_key else '⚠ NOT SET'}")
    logger.info(f"   Groq Key: {'configured' if settings.groq_api_key else '⚠ NOT SET'}")


@app.get("/")
async def root():
    return {
        "name": "CareerOS API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
