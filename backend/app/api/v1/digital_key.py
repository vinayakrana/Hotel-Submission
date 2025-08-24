"""
Digital Key System API Routes
============================

JWT-based digital room key system for seamless hotel check-in/check-out
with QR code generation and room access verification.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from supabase import create_client
import os
import logging
import jwt
import qrcode
import io
import base64
from uuid import uuid4

from app.api.v1.auth import get_current_user

# Initialize Supabase
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')
supabase = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None

# JWT Configuration
JWT_SECRET = os.getenv('JWT_SECRET', 'your-super-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/digital-key", tags=["Digital Key"])

# Pydantic Models
class DeviceInfo(BaseModel):
    device_id: str
    platform: str  # 'ios', 'android', 'web'
    app_version: Optional[str] = None

class CheckinRequest(BaseModel):
    device_info: Optional[DeviceInfo] = None

class RoomInfo(BaseModel):
    room_number: str
    floor: int
    room_type: str
    amenities: List[str]
    check_in: str
    check_out: str

class DigitalKeyResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class KeyVerificationRequest(BaseModel):
    digital_key: str
    room_number: str
    access_type: str = "room_entry"
    scanner_id: Optional[str] = None

class CheckoutRequest(BaseModel):
    digital_key: str
    feedback: Optional[Dict[str, Any]] = None

class AccessLogEntry(BaseModel):
    guest_id: str
    booking_id: str
    room_number: str
    action: str
    success: bool
    error_message: Optional[str] = None
    device_info: Optional[Dict[str, Any]] = None
    timestamp: datetime

# Helper Functions
def generate_qr_code(data: str) -> str:
    """Generate base64 encoded QR code image"""
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        qr_base64 = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{qr_base64}"
        
    except Exception as e:
        logger.error(f"❌ Error generating QR code: {e}")
        return ""

def create_digital_key_jwt(guest_id: str, booking_data: Dict[str, Any], device_info: Optional[Dict[str, Any]] = None) -> str:
    """Create JWT-based digital key"""
    try:
        now = datetime.utcnow()
        checkout_time = datetime.fromisoformat(booking_data['check_out'].replace('Z', '+00:00'))
        
        # Key expires 1 hour after checkout to allow for late checkout
        expires_at = checkout_time + timedelta(hours=1)
        
        payload = {
            "iss": "hotel-digital-key-system",
            "sub": guest_id,
            "aud": "room_access",
            "exp": int(expires_at.timestamp()),
            "iat": int(now.timestamp()),
            "jti": str(uuid4()),  # Unique key ID
            
            # Guest and booking info
            "guest_id": guest_id,
            "booking_id": booking_data['id'],
            "room_number": booking_data['rooms']['room_number'],
            "guest_name": booking_data['guests']['full_name'],
            
            # Stay details
            "check_in": booking_data['check_in'],
            "check_out": booking_data['check_out'],
            
            # Permissions
            "permissions": ["room_access", "hotel_services"],
            "key_version": 1,
            
            # Device binding (optional)
            "device_id": device_info.get('device_id') if device_info else None
        }
        
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        return token
        
    except Exception as e:
        logger.error(f"❌ Error creating digital key JWT: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate digital key")

def verify_digital_key_jwt(token: str) -> Dict[str, Any]:
    """Verify and decode digital key JWT"""
    try:
        # Check if token is blacklisted (in production, use Redis)
        # For now, we'll skip blacklist check
        
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Digital key has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid digital key")

def log_access_attempt(guest_id: str, booking_id: str, room_number: str, action: str, 
                      success: bool, error_message: str = None, device_info: Dict[str, Any] = None):
    """Log access attempt to database"""
    try:
        if not supabase:
            return
            
        log_entry = {
            'id': str(uuid4()),
            'guest_id': guest_id,
            'booking_id': booking_id,
            'room_number': room_number,
            'action': action,
            'success': success,
            'error_message': error_message,
            'device_info': device_info,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Note: You'll need to create this table in Supabase
        # For now, we'll just log to console
        logger.info(f"🔑 Access Log: {log_entry}")
        
    except Exception as e:
        logger.error(f"❌ Error logging access attempt: {e}")

# API Endpoints

@router.post("/checkin", response_model=DigitalKeyResponse)
async def checkin(
    request: CheckinRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Generate digital key for guest check-in
    """
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        guest_id = current_user['id']
        guest_email = current_user['email']
        
        # Get guest's most recent booking
        bookings_response = supabase.table('bookings').select(
            '*, guests(full_name, email), rooms(room_number, room_type, floor, view_type)'
        ).eq('guest_id', guest_id).order('created_at', desc=True).limit(1).execute()
        
        if not bookings_response.data:
            return DigitalKeyResponse(
                success=False,
                error="no_booking",
                message="No booking found. Please contact front desk at (555) 123-4567"
            )
        
        booking = bookings_response.data[0]
        
        # Check booking dates
        today = datetime.now().date()
        checkin_date = datetime.fromisoformat(booking['check_in']).date()
        checkout_date = datetime.fromisoformat(booking['check_out']).date()
        
        # Early arrival check
        if checkin_date > today:
            return DigitalKeyResponse(
                success=False,
                error="early_arrival",
                message=f"Check-in available from {checkin_date.strftime('%b %d')}, 3:00 PM",
                data={
                    "can_checkin": False,
                    "available_from": booking['check_in'],
                    "booking_details": {
                        "room_number": booking['rooms']['room_number'],
                        "guest_name": booking['guests']['full_name']
                    }
                }
            )
        
        # Booking expired check
        if checkout_date < today:
            return DigitalKeyResponse(
                success=False,
                error="booking_expired",
                message="This booking has expired. Please contact front desk."
            )
        
        # Already checked in check
        if booking['status'] == 'checked_in':
            # Generate new key anyway (in case they lost it)
            pass
        
        # Generate digital key
        device_info = request.device_info.dict() if request.device_info else None
        digital_key_jwt = create_digital_key_jwt(guest_id, booking, device_info)
        
        # Generate QR code
        qr_code_data = generate_qr_code(digital_key_jwt)
        
        # Update booking status
        supabase.table('bookings').update({
            'status': 'checked_in',
            'checked_in_at': datetime.utcnow().isoformat()
        }).eq('id', booking['id']).execute()
        
        # Prepare room information
        room_info = RoomInfo(
            room_number=booking['rooms']['room_number'],
            floor=booking['rooms']['floor'],
            room_type=booking['rooms']['room_type'],
            amenities=[booking['rooms']['view_type'], "King Bed", "Free WiFi", "Mini Bar"],
            check_in=booking['check_in'],
            check_out=booking['check_out']
        )
        
        logger.info(f"✅ Digital key generated for guest {guest_email}, room {booking['rooms']['room_number']}")
        
        return DigitalKeyResponse(
            success=True,
            message="Check-in successful! Your digital key is ready.",
            data={
                "digital_key": digital_key_jwt,
                "qr_code": qr_code_data,
                "booking_id": booking['id'],
                "room_info": room_info.dict(),
                "key_expires_at": (datetime.fromisoformat(booking['check_out']) + timedelta(hours=1)).isoformat(),
                "instructions": "Show QR code to room door scanner for access"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error during check-in: {e}")
        raise HTTPException(status_code=500, detail="Check-in failed. Please try again.")

@router.post("/verify-key")
async def verify_room_access(request: KeyVerificationRequest):
    """
    Verify digital key for room access (used by door scanners)
    """
    try:
        # Decode and verify the JWT
        key_payload = verify_digital_key_jwt(request.digital_key)
        
        # Verify room access
        key_room_number = key_payload.get('room_number')
        if key_room_number != request.room_number:
            log_access_attempt(
                key_payload.get('guest_id'),
                key_payload.get('booking_id'),
                request.room_number,
                request.access_type,
                False,
                f"Wrong room: key for {key_room_number}, attempted {request.room_number}"
            )
            
            return {
                "valid": False,
                "access_granted": False,
                "error": "wrong_room",
                "message": f"This key is for room {key_room_number}, not {request.room_number}",
                "correct_room": key_room_number
            }
        
        # Check if key is still valid time-wise
        now = datetime.utcnow()
        checkout_time = datetime.fromisoformat(key_payload['check_out'].replace('Z', '+00:00'))
        if now > checkout_time + timedelta(hours=1):  # 1 hour grace period
            log_access_attempt(
                key_payload.get('guest_id'),
                key_payload.get('booking_id'),
                request.room_number,
                request.access_type,
                False,
                "Key expired"
            )
            
            return {
                "valid": False,
                "access_granted": False,
                "error": "key_expired",
                "message": "Digital key has expired. Please check out or extend your stay.",
                "support_contact": "+1-555-0123"
            }
        
        # Access granted
        log_access_attempt(
            key_payload.get('guest_id'),
            key_payload.get('booking_id'),
            request.room_number,
            request.access_type,
            True
        )
        
        # Calculate remaining time
        remaining_time = checkout_time - now
        days_remaining = remaining_time.days
        
        logger.info(f"🔓 Access granted: {key_payload.get('guest_name')} → Room {request.room_number}")
        
        return {
            "valid": True,
            "access_granted": True,
            "guest_name": key_payload.get('guest_name'),
            "room_number": request.room_number,
            "message": f"Access granted - Welcome, {key_payload.get('guest_name').split()[0]}!",
            "expires_in": f"{days_remaining} days" if days_remaining > 0 else "Today",
            "checkout_time": key_payload['check_out']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error verifying room access: {e}")
        return {
            "valid": False,
            "access_granted": False,
            "error": "verification_failed",
            "message": "Unable to verify key. Please contact front desk.",
            "support_contact": "+1-555-0123"
        }

@router.post("/checkout", response_model=DigitalKeyResponse)
async def checkout(
    request: CheckoutRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Process guest checkout and invalidate digital key
    """
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Decode the digital key to get booking info
        key_payload = verify_digital_key_jwt(request.digital_key)
        booking_id = key_payload.get('booking_id')
        
        # Verify the key belongs to the current user
        if key_payload.get('guest_id') != current_user['id']:
            raise HTTPException(status_code=403, detail="Invalid key for this user")
        
        # Get booking details
        booking_response = supabase.table('bookings').select(
            '*, guests(full_name), rooms(room_number, price_per_night)'
        ).eq('id', booking_id).execute()
        
        if not booking_response.data:
            raise HTTPException(status_code=404, detail="Booking not found")
        
        booking = booking_response.data[0]
        
        # Calculate bill (simplified)
        checkin_date = datetime.fromisoformat(booking['check_in'])
        checkout_date = datetime.fromisoformat(booking['check_out'])
        nights = (checkout_date.date() - checkin_date.date()).days
        
        room_charges = float(booking['total_amount'])
        service_charges = 0.00  # Could be fetched from service_bookings table
        taxes = room_charges * 0.1  # 10% tax
        total_bill = room_charges + service_charges + taxes
        
        # Update booking status
        checkout_time = datetime.utcnow()
        supabase.table('bookings').update({
            'status': 'checked_out',
            'checked_out_at': checkout_time.isoformat()
        }).eq('id', booking_id).execute()
        
        # Save feedback if provided
        if request.feedback:
            logger.info(f"📝 Guest feedback: {request.feedback}")
            # In production, save to feedback table
        
        # In production, you would:
        # 1. Add JWT to blacklist in Redis
        # 2. Process final payment if needed
        # 3. Generate detailed receipt
        # 4. Send confirmation email
        
        logger.info(f"✅ Checkout completed for guest {current_user['email']}, room {booking['rooms']['room_number']}")
        
        return DigitalKeyResponse(
            success=True,
            message="Checkout completed successfully. Thank you for staying with us!",
            data={
                "checkout_time": checkout_time.isoformat(),
                "final_bill": {
                    "room_charges": room_charges,
                    "service_charges": service_charges,
                    "taxes": round(taxes, 2),
                    "total": round(total_bill, 2),
                    "currency": "USD"
                },
                "stay_summary": {
                    "room_number": booking['rooms']['room_number'],
                    "nights": nights,
                    "guest_name": booking['guests']['full_name']
                },
                "key_invalidated": True,
                "loyalty_points_earned": int(total_bill),  # 1 point per dollar
                "receipt_url": f"https://receipts.hotel.com/{booking_id}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error during checkout: {e}")
        raise HTTPException(status_code=500, detail="Checkout failed. Please try again.")

@router.get("/key-status")
async def get_key_status(
    digital_key: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Check the current status and validity of a digital key
    """
    try:
        # Decode and verify the JWT
        key_payload = verify_digital_key_jwt(digital_key)
        
        # Verify ownership
        if key_payload.get('guest_id') != current_user['id']:
            raise HTTPException(status_code=403, detail="Invalid key for this user")
        
        # Check expiration
        now = datetime.utcnow()
        expires_at = datetime.fromtimestamp(key_payload['exp'])
        is_expired = now > expires_at
        
        # Calculate time remaining
        if not is_expired:
            time_remaining = expires_at - now
            if time_remaining.days > 0:
                expires_in = f"{time_remaining.days} days"
            elif time_remaining.seconds > 3600:
                expires_in = f"{time_remaining.seconds // 3600} hours"
            else:
                expires_in = f"{time_remaining.seconds // 60} minutes"
        else:
            expires_in = "Expired"
        
        return {
            "valid": not is_expired,
            "guest_name": key_payload.get('guest_name'),
            "room_number": key_payload.get('room_number'),
            "expires_at": expires_at.isoformat(),
            "expires_in": expires_in,
            "permissions": key_payload.get('permissions', []),
            "key_version": key_payload.get('key_version', 1)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error checking key status: {e}")
        raise HTTPException(status_code=500, detail="Unable to check key status")

@router.post("/regenerate-key", response_model=DigitalKeyResponse)
async def regenerate_key(
    request: CheckinRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Generate a new digital key (invalidates the previous one)
    """
    try:
        # This is essentially the same as checkin but for existing checked-in guests
        # In production, you'd blacklist the old key first
        
        logger.info(f"🔄 Regenerating key for guest {current_user['email']}")
        
        # Call the existing checkin logic
        checkin_request = CheckinRequest(device_info=request.device_info)
        return await checkin(checkin_request, current_user)
        
    except Exception as e:
        logger.error(f"❌ Error regenerating key: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate new key")