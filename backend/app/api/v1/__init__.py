"""
API v1 Package
==============

Version 1 of the Hotel AI Concierge API endpoints.
All routes are prefixed with /api/v1
"""

from fastapi import APIRouter

# Import all route modules for initialization
from . import auth, admin, health
from .chat_routes import router as chat_router
from .user_routes import router as user_router

__all__ = [
    'auth'
    'admin',
    'health',
    'chat_router',
    'user_router'
]