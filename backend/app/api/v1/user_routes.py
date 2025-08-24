"""
User Routes - User profile, bookings, and settings management
===========================================================

Handles authenticated user operations:
- Historical bookings
- Active booking status
- User settings (update password, name, etc.)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any, List
from datetime import datetime, date
from supabase import create_client
import os
import logging
import bcrypt

from app.api.v1.auth import get_current_user

# Initialize Supabase
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')
supabase = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/user", tags=["User"])

# Pydantic Models
class UserProfile(BaseModel):
    id: str
    full_name: str
    email: str
    phone: Optional[str] = None
    created_at: str

class BookingHistory(BaseModel):
    id: str
    room_number: str
    room_type: str
    check_in: str
    check_out: str
    adults: int
    children: int
    total_amount: float
    status: str
    payment_status: str
    confirmation_code: str
    special_requests: Optional[str] = None
    created_at: str

class ActiveBooking(BaseModel):
    id: str
    room_number: str
    room_type: str
    check_in: str
    check_out: str
    adults: int
    children: int
    total_amount: float
    confirmation_code: str
    special_requests: Optional[str] = None
    days_remaining: int

class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

# User Profile Endpoints
@router.get("/profile", response_model=UserProfile)
async def get_user_profile(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get current user profile information"""
    try:
        return UserProfile(
            id=current_user['id'],
            full_name=current_user['full_name'],
            email=current_user['email'],
            phone=current_user.get('phone'),
            created_at=current_user['created_at']
        )
    except Exception as e:
        logger.error(f"❌ Error retrieving user profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve profile")

@router.put("/profile")
async def update_user_profile(
    profile_data: UpdateProfileRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update user profile information"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        update_data = {}
        if profile_data.full_name:
            update_data['full_name'] = profile_data.full_name
        if profile_data.phone:
            update_data['phone'] = profile_data.phone
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No update data provided")
        
        update_data['updated_at'] = datetime.now().isoformat()
        
        response = supabase.table('guests').update(update_data).eq('id', current_user['id']).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        logger.info(f"✅ Profile updated for user {current_user['email']}")
        
        return {
            "message": "Profile updated successfully",
            "updated_fields": list(update_data.keys()),
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error updating user profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to update profile")

# Booking Management Endpoints
@router.get("/bookings/history", response_model=List[BookingHistory])
async def get_booking_history(
    current_user: Dict[str, Any] = Depends(get_current_user),
    limit: int = 20,
    offset: int = 0
):
    """Get user's historical bookings"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        response = supabase.table('bookings').select('*, rooms(room_number, room_type)').eq('guest_id', current_user['id']).order('check_in', desc=True).range(offset, offset + limit - 1).execute()
        
        bookings_data = response.data if response.data else []
        
        bookings = []
        for booking in bookings_data:
            room_info = booking.get('rooms', {})
            bookings.append(BookingHistory(
                id=booking['id'],
                room_number=room_info.get('room_number', 'N/A'),
                room_type=room_info.get('room_type', 'N/A'),
                check_in=booking['check_in'],
                check_out=booking['check_out'],
                adults=booking['adults'],
                children=booking['children'],
                total_amount=float(booking['total_amount']),
                status=booking['status'],
                payment_status=booking['payment_status'],
                confirmation_code=booking['confirmation_code'],
                special_requests=booking.get('special_requests'),
                created_at=booking['created_at']
            ))
        
        logger.info(f"✅ Retrieved {len(bookings)} historical bookings for user {current_user['email']}")
        
        return bookings
        
    except Exception as e:
        logger.error(f"❌ Error retrieving booking history: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve booking history")

@router.get("/bookings/active", response_model=Optional[ActiveBooking])
async def get_active_booking(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get user's current active booking"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        today = date.today()
        
        # Get current active booking (checked in or confirmed for future)
        response = supabase.table('bookings').select('*, rooms(room_number, room_type)').eq('guest_id', current_user['id']).in_('status', ['confirmed', 'checked_in']).gte('check_out', today.isoformat()).execute()
        
        bookings_data = response.data if response.data else []
        
        if not bookings_data:
            logger.info(f"ℹ️ No active booking found for user {current_user['email']}")
            return None
        
        # Get the most recent booking
        booking = bookings_data[0]
        room_info = booking.get('rooms', {})
        
        # Calculate days remaining
        check_out_date = date.fromisoformat(booking['check_out'].split('T')[0])
        days_remaining = (check_out_date - today).days
        
        active_booking = ActiveBooking(
            id=booking['id'],
            room_number=room_info.get('room_number', 'N/A'),
            room_type=room_info.get('room_type', 'N/A'),
            check_in=booking['check_in'],
            check_out=booking['check_out'],
            adults=booking['adults'],
            children=booking['children'],
            total_amount=float(booking['total_amount']),
            confirmation_code=booking['confirmation_code'],
            special_requests=booking.get('special_requests'),
            days_remaining=days_remaining
        )
        
        logger.info(f"✅ Retrieved active booking for user {current_user['email']}")
        
        return active_booking
        
    except Exception as e:
        logger.error(f"❌ Error retrieving active booking: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve active booking")

@router.get("/bookings/{booking_id}")
async def get_booking_details(
    booking_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get specific booking details (must belong to current user)"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        response = supabase.table('bookings').select('*, rooms(room_number, room_type)').eq('id', booking_id).eq('guest_id', current_user['id']).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Booking not found or access denied")
        
        booking = response.data[0]
        room_info = booking.get('rooms', {})
        
        logger.info(f"✅ Retrieved booking details for user {current_user['email']}")
        
        return {
            "id": booking['id'],
            "room_number": room_info.get('room_number', 'N/A'),
            "room_type": room_info.get('room_type', 'N/A'),
            "check_in": booking['check_in'],
            "check_out": booking['check_out'],
            "adults": booking['adults'],
            "children": booking['children'],
            "total_amount": float(booking['total_amount']),
            "status": booking['status'],
            "payment_status": booking['payment_status'],
            "confirmation_code": booking['confirmation_code'],
            "special_requests": booking.get('special_requests'),
            "created_at": booking['created_at']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error retrieving booking details: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve booking details")

# User Settings Endpoints
@router.post("/settings/change-password")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Change user password (simplified for demo - in production would need proper password verification)"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # In a real application, you'd verify the current password first
        # For demo purposes, we'll just update to the new password
        
        # Hash the new password
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password_data.new_password.encode('utf-8'), salt)
        
        # Note: This is a simplified demo - in production you'd have proper password management
        logger.info(f"✅ Password change requested for user {current_user['email']} (demo mode)")
        
        return {
            "message": "Password change requested successfully (demo mode)",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Error changing password: {e}")
        raise HTTPException(status_code=500, detail="Failed to change password")

@router.get("/settings")
async def get_user_settings(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get user settings and preferences"""
    try:
        return {
            "user_id": current_user['id'],
            "email": current_user['email'],
            "full_name": current_user['full_name'],
            "phone": current_user.get('phone'),
            "account_created": current_user['created_at'],
            "settings": {
                "email_notifications": True,
                "sms_notifications": False,
                "marketing_emails": True
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Error retrieving user settings: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve settings")

@router.get("/dashboard")
async def get_user_dashboard(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get user dashboard with quick stats"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Get booking stats
        bookings_response = supabase.table('bookings').select('id, status, total_amount').eq('guest_id', current_user['id']).execute()
        bookings = bookings_response.data if bookings_response.data else []
        
        total_bookings = len(bookings)
        total_spent = sum(float(b['total_amount']) for b in bookings if b['total_amount'])
        completed_bookings = len([b for b in bookings if b['status'] == 'checked_out'])
        
        # Check for active booking
        today = date.today()
        active_booking_response = supabase.table('bookings').select('id').eq('guest_id', current_user['id']).in_('status', ['confirmed', 'checked_in']).gte('check_out', today.isoformat()).execute()
        has_active_booking = bool(active_booking_response.data)
        
        logger.info(f"✅ Retrieved dashboard data for user {current_user['email']}")
        
        return {
            "user_info": {
                "id": current_user['id'],
                "full_name": current_user['full_name'],
                "email": current_user['email']
            },
            "booking_stats": {
                "total_bookings": total_bookings,
                "completed_stays": completed_bookings,
                "total_spent": round(total_spent, 2),
                "average_booking_value": round(total_spent / total_bookings, 2) if total_bookings > 0 else 0
            },
            "current_status": {
                "has_active_booking": has_active_booking,
                "member_since": current_user['created_at']
            },
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Error retrieving user dashboard: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve dashboard")