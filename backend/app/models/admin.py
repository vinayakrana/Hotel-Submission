"""
Admin user model - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class AdminUser(BaseModel):
    """Admin user model for Supabase admin_users table"""
    
    id: str
    username: str
    email: str
    password_hash: str
    full_name: str
    role: str
    department: str
    phone: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        username: str,
        email: str,
        password_hash: str,
        full_name: str,
        role: str,
        department: str,
        phone: Optional[str] = None,
        is_active: bool = True
    ):
        """Create a new admin user instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'full_name': full_name,
            'role': role,
            'department': department,
            'phone': phone,
            'is_active': is_active,
            'created_at': datetime.utcnow().isoformat()
        }