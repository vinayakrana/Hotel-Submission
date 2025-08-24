"""
Booking Tools for AI Agent
==========================

This module provides booking-related tools for the AI agent to access real booking data.
All booking information comes from the Supabase database.
"""

import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Any
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()
logger = logging.getLogger(__name__)


class BookingTools:
    """Booking management tools for AI agent"""
    
    def __init__(self):
        self.supabase = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Supabase client"""
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if not supabase_url or not supabase_key:
                logger.error("Missing Supabase credentials in environment variables")
                return
                
            self.supabase: Client = create_client(supabase_url, supabase_key)
            logger.info("✅ Supabase client initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Error initializing Supabase client: {e}")
            self.supabase = None

    def get_all_bookings(self) -> List[Dict[str, Any]]:
        """Get all bookings in the system"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} bookings from database")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting all bookings: {e}")
            return []

    def check_booking_status(self, confirmation_code: str) -> Optional[Dict[str, Any]]:
        """Check booking status by confirmation code"""
        try:
            if not self.supabase:
                return None
                
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('confirmation_code', confirmation_code).execute()
            
            if response.data:
                booking = response.data[0]
                # Add payment status from payments table
                payment_response = self.supabase.table('payments').select('*').eq('booking_id', booking['id']).execute()
                if payment_response.data:
                    booking['payment_details'] = payment_response.data[0]
                    
                logger.info(f"✅ Retrieved booking {confirmation_code}")
                return booking
            else:
                logger.warning(f"⚠️ Booking {confirmation_code} not found")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error checking booking {confirmation_code}: {e}")
            return None

    def get_guest_bookings(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get all bookings for a specific guest"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('bookings').select('*, rooms(*)').eq('guest_id', guest_id).order('check_in', desc=True).execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} bookings for guest {guest_id}")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting bookings for guest {guest_id}: {e}")
            return []

    def get_bookings_by_date_range(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Get bookings within a specific date range"""
        try:
            if not self.supabase:
                return []
                
            # Using correct column names: check_in and check_out
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').gte('check_in', start_date.isoformat()).lte('check_out', end_date.isoformat()).execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} bookings for date range {start_date} to {end_date}")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting bookings for date range: {e}")
            return []

    def get_current_occupancy(self) -> Dict[str, Any]:
        """Get current hotel occupancy statistics"""
        try:
            if not self.supabase:
                return {'occupied_rooms': 0, 'total_rooms': 0, 'occupancy_rate': 0}
            
            today = date.today()
            
            # Get current bookings (checked in)
            current_bookings_response = self.supabase.table('bookings').select('room_id').eq('status', 'checked_in').lte('check_in', today.isoformat()).gte('check_out', today.isoformat()).execute()
            
            occupied_rooms = len(current_bookings_response.data)
            
            # Get total rooms
            total_rooms_response = self.supabase.table('rooms').select('id').execute()
            total_rooms = len(total_rooms_response.data)
            
            occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0
            
            result = {
                'occupied_rooms': occupied_rooms,
                'total_rooms': total_rooms,
                'occupancy_rate': round(occupancy_rate, 2),
                'available_rooms': total_rooms - occupied_rooms,
                'date': today.isoformat()
            }
            
            logger.info(f"✅ Current occupancy: {occupied_rooms}/{total_rooms} ({occupancy_rate:.1f}%)")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error getting current occupancy: {e}")
            return {'occupied_rooms': 0, 'total_rooms': 0, 'occupancy_rate': 0}

    def get_upcoming_arrivals(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """Get upcoming arrivals within specified days"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            end_date = today + timedelta(days=days_ahead)
            
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('status', 'confirmed').gte('check_in', today.isoformat()).lte('check_in', end_date.isoformat()).order('check_in').execute()
            
            arrivals = response.data
            logger.info(f"✅ Retrieved {len(arrivals)} upcoming arrivals in next {days_ahead} days")
            return arrivals
            
        except Exception as e:
            logger.error(f"❌ Error getting upcoming arrivals: {e}")
            return []

    def get_upcoming_departures(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """Get upcoming departures within specified days"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            end_date = today + timedelta(days=days_ahead)
            
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('status', 'checked_in').gte('check_out', today.isoformat()).lte('check_out', end_date.isoformat()).order('check_out').execute()
            
            departures = response.data
            logger.info(f"✅ Retrieved {len(departures)} upcoming departures in next {days_ahead} days")
            return departures
            
        except Exception as e:
            logger.error(f"❌ Error getting upcoming departures: {e}")
            return []

    def get_bookings_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get bookings by status (confirmed, checked_in, checked_out, cancelled)"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('status', status).execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} bookings with status {status}")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting bookings by status {status}: {e}")
            return []

    def get_bookings_by_payment_status(self, payment_status: str) -> List[Dict[str, Any]]:
        """Get bookings by payment status"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('payment_status', payment_status).execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} bookings with payment status {payment_status}")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting bookings by payment status {payment_status}: {e}")
            return []

    def get_todays_checkouts(self) -> List[Dict[str, Any]]:
        """Get all checkouts scheduled for today"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('check_out', today.isoformat()).eq('status', 'checked_in').execute()
            
            checkouts = response.data
            logger.info(f"✅ Retrieved {len(checkouts)} checkouts for today")
            return checkouts
            
        except Exception as e:
            logger.error(f"❌ Error getting today's checkouts: {e}")
            return []

    def get_todays_checkins(self) -> List[Dict[str, Any]]:
        """Get all check-ins scheduled for today"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            
            response = self.supabase.table('bookings').select('*, guests(*), rooms(*)').eq('check_in', today.isoformat()).eq('status', 'confirmed').execute()
            
            checkins = response.data
            logger.info(f"✅ Retrieved {len(checkins)} check-ins for today")
            return checkins
            
        except Exception as e:
            logger.error(f"❌ Error getting today's check-ins: {e}")
            return []

    def get_booking_revenue_summary(self, start_date: date = None, end_date: date = None) -> Dict[str, Any]:
        """Get revenue summary for bookings in a date range"""
        try:
            if not self.supabase:
                return {'total_revenue': 0, 'booking_count': 0, 'average_booking_value': 0}
            
            query = self.supabase.table('bookings').select('total_amount, status')
            
            if start_date:
                query = query.gte('check_in', start_date.isoformat())
            if end_date:
                query = query.lte('check_out', end_date.isoformat())
                
            # Only count confirmed and completed bookings
            query = query.in_('status', ['confirmed', 'checked_in', 'checked_out'])
            
            response = query.execute()
            bookings = response.data
            
            total_revenue = sum(float(b['total_amount']) for b in bookings if b['total_amount'])
            booking_count = len(bookings)
            avg_value = total_revenue / booking_count if booking_count > 0 else 0
            
            result = {
                'total_revenue': round(total_revenue, 2),
                'booking_count': booking_count,
                'average_booking_value': round(avg_value, 2),
                'date_range': {
                    'start': start_date.isoformat() if start_date else 'all-time',
                    'end': end_date.isoformat() if end_date else 'all-time'
                }
            }
            
            logger.info(f"✅ Revenue summary: ${total_revenue:.2f} from {booking_count} bookings")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error getting booking revenue summary: {e}")
            return {'total_revenue': 0, 'booking_count': 0, 'average_booking_value': 0}

    def create_new_booking(
        self,
        guest_id: str,
        room_id: str,
        check_in: date,
        check_out: date,
        adults: int = 1,
        children: int = 0,
        total_amount: float = 0.0,
        special_requests: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Create a new booking in the database"""
        try:
            if not self.supabase:
                logger.error("❌ Supabase client not available")
                return None
            
            # Import here to avoid circular imports
            from app.models.booking import Booking
            import uuid
            
            # Generate confirmation code
            confirmation_code = f"HTL{uuid.uuid4().hex[:8].upper()}"
            
            # Create booking data
            booking_data = {
                'id': str(uuid.uuid4()),
                'guest_id': guest_id,
                'room_id': room_id,
                'check_in': check_in.isoformat(),
                'check_out': check_out.isoformat(),
                'adults': adults,
                'children': children,
                'total_amount': total_amount,
                'status': 'confirmed',
                'payment_status': 'pending',
                'confirmation_code': confirmation_code,
                'special_requests': special_requests,
                'created_at': datetime.utcnow().isoformat()
            }
            
            # Insert into database
            response = self.supabase.table('bookings').insert(booking_data).execute()
            
            if response.data:
                created_booking = response.data[0]
                logger.info(f"✅ Created booking {confirmation_code} for guest {guest_id}")
                return created_booking
            else:
                logger.error(f"❌ Failed to create booking - no data returned")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error creating new booking: {e}")
            return None

    def update_booking_status(self, booking_id: str, status: str) -> bool:
        """Update booking status (confirmed, checked_in, checked_out, cancelled)"""
        try:
            if not self.supabase:
                return False
                
            response = self.supabase.table('bookings').update({
                'status': status,
                'updated_at': datetime.utcnow().isoformat()
            }).eq('id', booking_id).execute()
            
            if response.data:
                logger.info(f"✅ Updated booking {booking_id} status to {status}")
                return True
            else:
                logger.error(f"❌ Failed to update booking status")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error updating booking status: {e}")
            return False

    def update_payment_status(self, booking_id: str, payment_status: str) -> bool:
        """Update booking payment status (pending, paid, failed)"""
        try:
            if not self.supabase:
                return False
                
            response = self.supabase.table('bookings').update({
                'payment_status': payment_status,
                'updated_at': datetime.utcnow().isoformat()
            }).eq('id', booking_id).execute()
            
            if response.data:
                logger.info(f"✅ Updated booking {booking_id} payment status to {payment_status}")
                return True
            else:
                logger.error(f"❌ Failed to update payment status")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error updating payment status: {e}")
            return False

    def cancel_booking(self, booking_id: str, reason: Optional[str] = None) -> bool:
        """Cancel a booking"""
        try:
            if not self.supabase:
                return False
                
            update_data = {
                'status': 'cancelled',
                'updated_at': datetime.utcnow().isoformat()
            }
            
            if reason:
                update_data['special_requests'] = f"CANCELLED: {reason}"
                
            response = self.supabase.table('bookings').update(update_data).eq('id', booking_id).execute()
            
            if response.data:
                logger.info(f"✅ Cancelled booking {booking_id}")
                return True
            else:
                logger.error(f"❌ Failed to cancel booking")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error cancelling booking: {e}")
            return False

    def check_room_availability(self, room_id: str, check_in: date, check_out: date) -> bool:
        """Check if a room is available for the given dates"""
        try:
            if not self.supabase:
                return False
                
            # Check for overlapping bookings
            response = self.supabase.table('bookings').select('id').eq('room_id', room_id).neq('status', 'cancelled').or_(
                f'and(check_in.lte.{check_in.isoformat()},check_out.gt.{check_in.isoformat()}),'
                f'and(check_in.lt.{check_out.isoformat()},check_out.gte.{check_out.isoformat()}),'
                f'and(check_in.gte.{check_in.isoformat()},check_out.lte.{check_out.isoformat()})'
            ).execute()
            
            is_available = len(response.data) == 0
            
            if is_available:
                logger.info(f"✅ Room {room_id} is available for {check_in} to {check_out}")
            else:
                logger.info(f"❌ Room {room_id} is not available for {check_in} to {check_out}")
                
            return is_available
            
        except Exception as e:
            logger.error(f"❌ Error checking room availability: {e}")
            return False


# Create global instance
booking_tools = BookingTools()

# Export individual functions for direct use by agent
def get_all_bookings() -> List[Dict[str, Any]]:
    """Get all bookings"""
    return booking_tools.get_all_bookings()

def check_booking_status(confirmation_code: str) -> Optional[Dict[str, Any]]:
    """Check booking status by confirmation code"""
    return booking_tools.check_booking_status(confirmation_code)

def get_guest_bookings(guest_id: str) -> List[Dict[str, Any]]:
    """Get bookings for a specific guest"""
    return booking_tools.get_guest_bookings(guest_id)

def get_current_occupancy() -> Dict[str, Any]:
    """Get current hotel occupancy"""
    return booking_tools.get_current_occupancy()

def get_upcoming_arrivals(days_ahead: int = 7) -> List[Dict[str, Any]]:
    """Get upcoming arrivals"""
    return booking_tools.get_upcoming_arrivals(days_ahead)

def get_upcoming_departures(days_ahead: int = 7) -> List[Dict[str, Any]]:
    """Get upcoming departures"""
    return booking_tools.get_upcoming_departures(days_ahead)

def get_todays_checkouts() -> List[Dict[str, Any]]:
    """Get today's checkouts"""
    return booking_tools.get_todays_checkouts()

def get_todays_checkins() -> List[Dict[str, Any]]:
    """Get today's check-ins"""
    return booking_tools.get_todays_checkins()

def create_new_booking(
    guest_id: str,
    room_id: str,
    check_in: date,
    check_out: date,
    adults: int = 1,
    children: int = 0,
    total_amount: float = 0.0,
    special_requests: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Create a new booking"""
    return booking_tools.create_new_booking(
        guest_id=guest_id,
        room_id=room_id,
        check_in=check_in,
        check_out=check_out,
        adults=adults,
        children=children,
        total_amount=total_amount,
        special_requests=special_requests
    )

def update_booking_status(booking_id: str, status: str) -> bool:
    """Update booking status"""
    return booking_tools.update_booking_status(booking_id, status)

def update_payment_status(booking_id: str, payment_status: str) -> bool:
    """Update booking payment status"""
    return booking_tools.update_payment_status(booking_id, payment_status)

def cancel_booking(booking_id: str, reason: Optional[str] = None) -> bool:
    """Cancel a booking"""
    return booking_tools.cancel_booking(booking_id, reason)

def check_room_availability(room_id: str, check_in: date, check_out: date) -> bool:
    """Check if room is available for dates"""
    return booking_tools.check_room_availability(room_id, check_in, check_out)