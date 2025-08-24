"""
Guest model - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class Guest(BaseModel):
    """Guest user model for Supabase guests table"""
    
    id: str
    full_name: str
    email: str
    phone: Optional[str] = None
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(cls, full_name: str, email: str, phone: Optional[str] = None):
        """Create a new guest instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'full_name': full_name,
            'email': email,
            'phone': phone,
            'created_at': datetime.utcnow().isoformat()
        }