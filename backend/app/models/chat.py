"""
Chat models - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class Chat(BaseModel):
    """Chat session model"""
    
    id: str
    guest_id: str
    session_title: Optional[str] = None
    status: str  # 'active', 'archived', 'closed'
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        guest_id: str,
        session_title: Optional[str] = None,
        status: str = 'active'
    ):
        """Create a new chat session instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'guest_id': guest_id,
            'session_title': session_title,
            'status': status,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }


class ChatMessage(BaseModel):
    """Chat message model"""
    
    id: str
    chat_id: str
    guest_id: str
    message: str
    sender: str  # 'guest', 'agent', 'system'
    message_type: str  # 'text', 'image', 'file', 'system'
    agent_response: Optional[str] = None
    sentiment_score: Optional[float] = None
    sentiment_label: Optional[str] = None
    wellness_flags: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        chat_id: str,
        guest_id: str,
        message: str,
        sender: str = 'guest',
        message_type: str = 'text',
        agent_response: Optional[str] = None,
        sentiment_score: Optional[float] = None,
        sentiment_label: Optional[str] = None,
        wellness_flags: Optional[Dict[str, Any]] = None
    ):
        """Create a new chat message instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'chat_id': chat_id,
            'guest_id': guest_id,
            'message': message,
            'sender': sender,
            'message_type': message_type,
            'agent_response': agent_response,
            'sentiment_score': sentiment_score,
            'sentiment_label': sentiment_label,
            'wellness_flags': wellness_flags,
            'created_at': datetime.utcnow().isoformat()
        }