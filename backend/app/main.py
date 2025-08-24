"""
AI-Powered Hotel Concierge - FastAPI Main Application
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from loguru import logger

from app.core.config import settings
from app.core.database import db_manager, check_database_health
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("🚀 Starting AI-Powered Hotel Concierge API")
    
    # Initialize Supabase database connection
    if db_manager.is_connected():
        logger.info("✅ Database connection established successfully")
    else:
        logger.warning("⚠️ Database connection failed - check Supabase credentials")
    
    # Initialize AI services
    try:
        from app.services import master_agent
        logger.info("🤖 Master Agent system initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize Master Agent: {e}")
    
    yield
    
    logger.info("🛑 Shutting down AI-Powered Hotel Concierge API")


# Initialize FastAPI application
app = FastAPI(
    title="AI-Powered Hotel Concierge API",
    description="Next-generation guest experience platform with AI-powered conversational concierge",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan
)

# Add middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI-Powered Hotel Concierge API is running",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT
    }
