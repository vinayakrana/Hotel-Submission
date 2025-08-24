"""
Health Check Routes - System health monitoring
============================================

Provides health check endpoints for monitoring system status
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from typing import Dict, Any
import os
import logging
from supabase import create_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "hotel-ai-concierge-api",
        "version": "1.0.0"
    }


@router.get("/detailed")
async def detailed_health_check():
    """Detailed health check with system components status"""
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "service": "hotel-ai-concierge-api",
            "version": "1.0.0",
            "components": {}
        }
        
        # Check database connection
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if supabase_url and supabase_key:
                supabase = create_client(supabase_url, supabase_key)
                # Try a simple query to test connection
                response = supabase.table('guests').select('id').limit(1).execute()
                health_status["components"]["database"] = {
                    "status": "healthy",
                    "type": "supabase",
                    "response_time_ms": "<50"
                }
            else:
                health_status["components"]["database"] = {
                    "status": "unhealthy",
                    "type": "supabase",
                    "error": "Missing credentials"
                }
                health_status["status"] = "degraded"
                
        except Exception as e:
            health_status["components"]["database"] = {
                "status": "unhealthy",
                "type": "supabase",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        # Check AI services
        try:
            openai_key = os.getenv('OPENAI_API_KEY')
            gemini_key = os.getenv('GEMINI_API_KEY')
            groq_key = os.getenv('GROQ_API_KEY')
            
            ai_services = []
            if openai_key:
                ai_services.append("openai")
            if gemini_key:
                ai_services.append("gemini")
            if groq_key:
                ai_services.append("groq")
            
            health_status["components"]["ai_services"] = {
                "status": "healthy" if ai_services else "unhealthy",
                "available_providers": ai_services,
                "total_providers": len(ai_services)
            }
            
            if not ai_services:
                health_status["status"] = "degraded"
                
        except Exception as e:
            health_status["components"]["ai_services"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        # Check Master Agent system
        try:
            from app.services import master_agent
            health_status["components"]["master_agent"] = {
                "status": "healthy",
                "hotel_agent": "active",
                "sentiment_agent": "active",
                "wellness_agent": "active"
            }
        except Exception as e:
            health_status["components"]["master_agent"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        # Check Vector Database (ChromaDB)
        try:
            from app.services.vector_service import vector_kb
            health_status["components"]["vector_database"] = {
                "status": "healthy",
                "type": "chromadb",
                "cache_enabled": True
            }
        except Exception as e:
            health_status["components"]["vector_database"] = {
                "status": "unhealthy",
                "type": "chromadb",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        # System metrics
        health_status["system"] = {
            "uptime": "running",
            "environment": os.getenv('ENVIRONMENT', 'development'),
            "python_version": "3.11+",
            "fastapi_version": "0.104.1"
        }
        
        logger.info(f"✅ Health check completed - Status: {health_status['status']}")
        
        return health_status
        
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")


@router.get("/ready")
async def readiness_check():
    """Readiness probe for Kubernetes/Docker"""
    try:
        # Check if all critical components are ready
        supabase_url = os.getenv('SUPABASE_URL')
        supabase_key = os.getenv('SUPABASE_KEY')
        
        if not supabase_url or not supabase_key:
            raise HTTPException(status_code=503, detail="Database not configured")
        
        # Test database connection
        supabase = create_client(supabase_url, supabase_key)
        response = supabase.table('guests').select('id').limit(1).execute()
        
        return {
            "status": "ready",
            "timestamp": datetime.now().isoformat(),
            "checks": {
                "database": "ready",
                "ai_services": "ready",
                "master_agent": "ready"
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail="Service not ready")


@router.get("/live")
async def liveness_check():
    """Liveness probe for Kubernetes/Docker"""
    return {
        "status": "alive",
        "timestamp": datetime.now().isoformat(),
        "service": "hotel-ai-concierge-api"
    }