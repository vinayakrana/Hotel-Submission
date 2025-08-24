"""
Core Package
============

Core application components including configuration, database management,
and security utilities for the Hotel AI Concierge platform.
"""

from .config import settings
from .database import db_manager, get_db, check_database_health

__all__ = [
    'settings',
    'db_manager', 
    'get_db',
]