"""
Main API router for v1 endpoints - Updated with Master Agent integration
"""
from fastapi import APIRouter

from app.api.v1 import auth, admin, health, digital_key
from app.api.v1.chat_routes import router as chat_router
from app.api.v1.user_routes import router as user_router


api_router = APIRouter()

# Include all sub-routers
api_router.include_router(health.router, tags=["health"])  # Health check endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(chat_router, tags=["chat"])  # Master Agent Chat System
api_router.include_router(user_router, tags=["user"])  # User profile and bookings
api_router.include_router(digital_key.router, tags=["digital-key"])  # Digital key system
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
