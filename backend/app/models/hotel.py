"""
Hotel and Room models - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class Room(BaseModel):
    """Hotel room model for Supabase rooms table"""
    
    id: str
    room_number: str
    room_type: str
    floor: int
    price_per_night: float
    status: str  # 'Available', 'Occupied', 'Maintenance', 'Out of Order'
    view_type: str
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        room_number: str,
        room_type: str,
        floor: int,
        price_per_night: float,
        view_type: str,
        status: str = 'Available'
    ):
        """Create a new room instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'room_number': room_number,
            'room_type': room_type,
            'floor': floor,
            'price_per_night': price_per_night,
            'status': status,
            'view_type': view_type,
            'created_at': datetime.utcnow().isoformat()
        }


class Service(BaseModel):
    """Hotel service model for Supabase services table"""
    
    id: str
    name: str
    description: str
    category: str
    price: float
    duration_minutes: int
    availability: bool
    requires_booking: bool
    location: str
    is_active: bool
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        name: str,
        description: str,
        category: str,
        price: float,
        duration_minutes: int,
        location: str,
        requires_booking: bool = True,
        availability: bool = True,
        is_active: bool = True
    ):
        """Create a new service instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'name': name,
            'description': description,
            'category': category,
            'price': price,
            'duration_minutes': duration_minutes,
            'availability': availability,
            'requires_booking': requires_booking,
            'location': location,
            'is_active': is_active,
            'created_at': datetime.utcnow().isoformat()
        }


# Legacy Hotel class for compatibility (can be removed if not used)
class Hotel(BaseModel):
    """Basic hotel information model"""
    
    id: str
    name: str
    address: str
    phone: str
    email: str
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }