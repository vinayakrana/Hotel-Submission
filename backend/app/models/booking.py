"""
Booking model - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class Booking(BaseModel):
    """Hotel booking model for Supabase bookings table"""
    
    id: str
    guest_id: str
    room_id: str
    check_in: datetime
    check_out: datetime
    adults: int
    children: int
    total_amount: float
    status: str  # 'Confirmed', 'Completed', 'Cancelled'
    payment_status: str  # 'Paid', 'Pending'
    confirmation_code: str
    special_requests: Optional[str] = None
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        guest_id: str,
        room_id: str,
        check_in: datetime,
        check_out: datetime,
        adults: int,
        children: int,
        total_amount: float,
        special_requests: Optional[str] = None
    ):
        """Create a new booking instance for database insertion"""
        confirmation_code = f"HTL{uuid.uuid4().hex[:8].upper()}"
        
        return {
            'id': str(uuid.uuid4()),
            'guest_id': guest_id,
            'room_id': room_id,
            'check_in': check_in.isoformat(),
            'check_out': check_out.isoformat(),
            'adults': adults,
            'children': children,
            'total_amount': total_amount,
            'status': 'Confirmed',
            'payment_status': 'Pending',
            'confirmation_code': confirmation_code,
            'special_requests': special_requests,
            'created_at': datetime.utcnow().isoformat()
        }