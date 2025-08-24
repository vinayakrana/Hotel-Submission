"""
Guest Tools for AI Agent
========================

This module provides guest-related tools for the AI agent to access real guest data.
All guest information comes from the Supabase database.
"""

import os
from datetime import datetime, date
from typing import List, Dict, Optional, Any
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()
logger = logging.getLogger(__name__)


class GuestTools:
    """Guest management tools for AI agent"""
    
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

    def get_all_guests(self) -> List[Dict[str, Any]]:
        """Get all guests"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('guests').select('*').execute()
            guests = response.data
            
            logger.info(f"✅ Retrieved {len(guests)} guests")
            return guests
            
        except Exception as e:
            logger.error(f"❌ Error getting all guests: {e}")
            return []

    def get_guest_by_id(self, guest_id: str) -> Optional[Dict[str, Any]]:
        """Get guest details by ID"""
        try:
            if not self.supabase:
                return None
                
            response = self.supabase.table('guests').select('*').eq('id', guest_id).execute()
            
            if response.data:
                guest = response.data[0]
                logger.info(f"✅ Retrieved guest {guest_id} details")
                return guest
            else:
                logger.warning(f"⚠️ Guest {guest_id} not found")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting guest {guest_id}: {e}")
            return None

    def get_guest_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get guest details by email"""
        try:
            if not self.supabase:
                return None
                
            response = self.supabase.table('guests').select('*').eq('email', email).execute()
            
            if response.data:
                guest = response.data[0]
                logger.info(f"✅ Retrieved guest by email {email}")
                return guest
            else:
                logger.warning(f"⚠️ Guest with email {email} not found")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting guest by email {email}: {e}")
            return None

    def get_guest_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        """Get guest details by phone number"""
        try:
            if not self.supabase:
                return None
                
            response = self.supabase.table('guests').select('*').eq('phone', phone).execute()
            
            if response.data:
                guest = response.data[0]
                logger.info(f"✅ Retrieved guest by phone {phone}")
                return guest
            else:
                logger.warning(f"⚠️ Guest with phone {phone} not found")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting guest by phone {phone}: {e}")
            return None

    def search_guests_by_name(self, name: str) -> List[Dict[str, Any]]:
        """Search guests by name (partial match in full_name field)"""
        try:
            if not self.supabase:
                return []
                
            # Search in full_name field (not first_name/last_name as they don't exist)
            response = self.supabase.table('guests').select('*').ilike('full_name', f'%{name}%').execute()
            guests = response.data
            
            logger.info(f"✅ Found {len(guests)} guests matching name '{name}'")
            return guests
            
        except Exception as e:
            logger.error(f"❌ Error searching guests by name {name}: {e}")
            return []

    def get_guest_preferences(self, guest_id: str) -> Dict[str, Any]:
        """Get guest preferences from guest_preferences_detailed table"""
        try:
            if not self.supabase:
                return {}
                
            # First get guest basic info
            guest_response = self.supabase.table('guests').select('*').eq('id', guest_id).execute()
            
            if not guest_response.data:
                logger.warning(f"⚠️ Guest {guest_id} not found")
                return {}
            
            # Get detailed preferences from guest_preferences_detailed table
            pref_response = self.supabase.table('guest_preferences_detailed').select('*').eq('guest_id', guest_id).execute()
            
            preferences = {}
            if pref_response.data:
                pref_data = pref_response.data[0]
                preferences = pref_data.get('preferences', {})
                preferences['last_updated'] = pref_data.get('updated_at')
                
            logger.info(f"✅ Retrieved preferences for guest {guest_id}")
            return preferences
                
        except Exception as e:
            logger.error(f"❌ Error getting preferences for guest {guest_id}: {e}")
            return {}

    def get_guest_stay_history(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get guest's stay history"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('bookings').select('*, rooms(*)').eq('guest_id', guest_id).order('check_in', desc=True).execute()
            stay_history = response.data
            
            logger.info(f"✅ Retrieved {len(stay_history)} stays for guest {guest_id}")
            return stay_history
            
        except Exception as e:
            logger.error(f"❌ Error getting stay history for guest {guest_id}: {e}")
            return []

    def get_guest_current_stay(self, guest_id: str) -> Optional[Dict[str, Any]]:
        """Get guest's current active booking"""
        try:
            if not self.supabase:
                return None
                
            today = date.today()
            response = self.supabase.table('bookings').select('*, rooms(*)').eq('guest_id', guest_id).eq('status', 'checked_in').lte('check_in', today.isoformat()).gte('check_out', today.isoformat()).execute()
            
            if response.data:
                current_stay = response.data[0]
                logger.info(f"✅ Retrieved current stay for guest {guest_id}")
                return current_stay
            else:
                logger.info(f"ℹ️ No current stay found for guest {guest_id}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting current stay for guest {guest_id}: {e}")
            return None

    def get_guest_feedback(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get all feedback from a guest"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('guest_feedback').select('*, bookings(*)').eq('guest_id', guest_id).execute()
            feedback = response.data
            
            logger.info(f"✅ Retrieved {len(feedback)} feedback entries for guest {guest_id}")
            return feedback
            
        except Exception as e:
            logger.error(f"❌ Error getting feedback for guest {guest_id}: {e}")
            return []

    def get_guest_service_bookings(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get all service bookings for a guest"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('service_bookings').select('*, services(*)').eq('guest_id', guest_id).order('booking_date', desc=True).execute()
            service_bookings = response.data
            
            logger.info(f"✅ Retrieved {len(service_bookings)} service bookings for guest {guest_id}")
            return service_bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting service bookings for guest {guest_id}: {e}")
            return []

    def get_guest_payments(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get payment history for a guest"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('payments').select('*, bookings(*)').eq('guest_id', guest_id).execute()
            payments = response.data
            
            logger.info(f"✅ Retrieved {len(payments)} payments for guest {guest_id}")
            return payments
            
        except Exception as e:
            logger.error(f"❌ Error getting payments for guest {guest_id}: {e}")
            return []

    def get_guests_with_upcoming_bookings(self) -> List[Dict[str, Any]]:
        """Get guests who have upcoming bookings"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            
            # Get upcoming bookings
            bookings_response = self.supabase.table('bookings').select('guest_id, guests(*)').gte('check_in', today.isoformat()).eq('status', 'confirmed').execute()
            
            # Deduplicate guests
            unique_guests = {}
            for booking in bookings_response.data:
                if booking['guest_id'] and booking['guests']:
                    guest_id = booking['guest_id']
                    if guest_id not in unique_guests:
                        unique_guests[guest_id] = booking['guests']
            
            guests = list(unique_guests.values())
            logger.info(f"✅ Retrieved {len(guests)} guests with upcoming bookings")
            return guests
            
        except Exception as e:
            logger.error(f"❌ Error getting guests with upcoming bookings: {e}")
            return []

    def get_guest_total_spent(self, guest_id: str) -> Dict[str, Any]:
        """Calculate total amount spent by a guest"""
        try:
            if not self.supabase:
                return {'total_spent': 0, 'booking_count': 0}
                
            # Get all completed bookings for the guest
            bookings_response = self.supabase.table('bookings').select('total_amount').eq('guest_id', guest_id).in_('status', ['checked_out']).execute()
            
            total_spent = sum(float(b['total_amount']) for b in bookings_response.data if b['total_amount'])
            booking_count = len(bookings_response.data)
            
            result = {
                'guest_id': guest_id,
                'total_spent': round(total_spent, 2),
                'booking_count': booking_count,
                'average_booking_value': round(total_spent / booking_count, 2) if booking_count > 0 else 0
            }
            
            logger.info(f"✅ Guest {guest_id} total spent: ${total_spent:.2f} across {booking_count} bookings")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error calculating total spent for guest {guest_id}: {e}")
            return {'total_spent': 0, 'booking_count': 0}


# Create global instance
guest_tools = GuestTools()

# Export individual functions for direct use by agent
def get_all_guests() -> List[Dict[str, Any]]:
    """Get all guests"""
    return guest_tools.get_all_guests()

def get_guest_by_id(guest_id: str) -> Optional[Dict[str, Any]]:
    """Get guest by ID"""
    return guest_tools.get_guest_by_id(guest_id)

def get_guest_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get guest by email"""
    return guest_tools.get_guest_by_email(email)

def search_guests_by_name(name: str) -> List[Dict[str, Any]]:
    """Search guests by name"""
    return guest_tools.search_guests_by_name(name)

def get_guest_preferences(guest_id: str) -> Dict[str, Any]:
    """Get guest preferences"""
    return guest_tools.get_guest_preferences(guest_id)

def get_guest_current_stay(guest_id: str) -> Optional[Dict[str, Any]]:
    """Get guest's current stay"""
    return guest_tools.get_guest_current_stay(guest_id)

def get_guest_feedback(guest_id: str) -> List[Dict[str, Any]]:
    """Get guest feedback"""
    return guest_tools.get_guest_feedback(guest_id)

def get_guest_total_spent(guest_id: str) -> Dict[str, Any]:
    """Get total amount spent by guest"""
    return guest_tools.get_guest_total_spent(guest_id)