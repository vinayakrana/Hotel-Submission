"""
Database Models Package
=======================

Pydantic/SQLModel models for database entities and API schemas.
Designed to work with Supabase database backend.
"""

from .guest import Guest
from .booking import Booking  
from .hotel import Hotel, Room, Service
from .admin import AdminUser
from .alert import Alert, AlertClass, AlertPriority, AlertStatus
from .chat import Chat, ChatMessage
from .knowledge import KnowledgeDocument

__all__ = [
    'Guest',
    'Booking',
    'Hotel', 
    'Room',
    'Service',
    'AdminUser',
    'Alert',
    'AlertClass',
    'AlertPriority', 
    'AlertStatus',
    'Chat',
    'ChatMessage',
    'KnowledgeDocument'
]