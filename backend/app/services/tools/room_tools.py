"""
Room Tools for AI Agent
=======================

This module provides room-related tools for the AI agent to access real hotel data.
All room information comes from the Supabase database.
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


class RoomTools:
    """Room management tools for AI agent"""
    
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

    def get_all_rooms(self) -> List[Dict[str, Any]]:
        """Get all rooms in the hotel with their details"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').execute()
            rooms = response.data
            
            logger.info(f"✅ Retrieved {len(rooms)} rooms from database")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting all rooms: {e}")
            return []

    def get_available_rooms(self, check_in: date, check_out: date, guests: int = 1) -> List[Dict[str, Any]]:
        """Get available rooms for specific dates"""
        try:
            if not self.supabase:
                return []
            
            # Get all rooms first
            all_rooms_response = self.supabase.table('rooms').select('*').execute()
            all_rooms = all_rooms_response.data
            
            # Get bookings that conflict with the requested dates
            # Using correct column names: check_in and check_out (not check_in_date/check_out_date)
            bookings_response = self.supabase.table('bookings').select('*').lte('check_in', check_out.isoformat()).gte('check_out', check_in.isoformat()).execute()
            conflicting_bookings = bookings_response.data
            
            # Get room IDs that are booked
            booked_room_ids = [booking['room_id'] for booking in conflicting_bookings if booking['status'] in ['confirmed', 'checked_in']]
            
            # Filter available rooms based on status and bookings
            # Note: capacity column doesn't exist in schema, so we can't filter by guest count
            available_rooms = [
                room for room in all_rooms 
                if room['id'] not in booked_room_ids 
                and room['status'] == 'Available'  # Capital 'A' as per schema default
            ]
            
            logger.info(f"✅ Found {len(available_rooms)} available rooms for {check_in} to {check_out}")
            return available_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting available rooms: {e}")
            return []

    def get_room_by_number(self, room_number: str) -> Optional[Dict[str, Any]]:
        """Get specific room details by room number"""
        try:
            if not self.supabase:
                return None
                
            response = self.supabase.table('rooms').select('*').eq('room_number', room_number).execute()
            
            if response.data:
                room = response.data[0]
                logger.info(f"✅ Retrieved room {room_number} details")
                return room
            else:
                logger.warning(f"⚠️ Room {room_number} not found")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting room {room_number}: {e}")
            return None

    def get_rooms_by_type(self, room_type: str) -> List[Dict[str, Any]]:
        """Get all rooms of a specific type"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('room_type', room_type).execute()
            rooms = response.data
            
            logger.info(f"✅ Retrieved {len(rooms)} rooms of type {room_type}")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms by type {room_type}: {e}")
            return []

    def get_rooms_by_floor(self, floor: int) -> List[Dict[str, Any]]:
        """Get all rooms on a specific floor"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('floor', floor).execute()
            rooms = response.data
            
            logger.info(f"✅ Retrieved {len(rooms)} rooms on floor {floor}")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms by floor {floor}: {e}")
            return []

    def get_rooms_by_view(self, view_type: str) -> List[Dict[str, Any]]:
        """Get all rooms with a specific view type"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('view_type', view_type).execute()
            rooms = response.data
            
            logger.info(f"✅ Retrieved {len(rooms)} rooms with {view_type} view")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms by view {view_type}: {e}")
            return []

    def get_room_types_and_pricing(self) -> List[Dict[str, Any]]:
        """Get unique room types with their pricing information"""
        try:
            if not self.supabase:
                return []
            
            # Get unique room types with pricing
            response = self.supabase.table('rooms').select('room_type, price_per_night').execute()
            
            # Group by room type to get unique types with price ranges
            room_types = {}
            for room in response.data:
                room_type = room['room_type']
                price = room['price_per_night']
                
                if room_type and price:  # Check for null values
                    if room_type not in room_types:
                        room_types[room_type] = {
                            'room_type': room_type,
                            'min_price': price, 
                            'max_price': price, 
                            'count': 1
                        }
                    else:
                        room_types[room_type]['min_price'] = min(room_types[room_type]['min_price'], price)
                        room_types[room_type]['max_price'] = max(room_types[room_type]['max_price'], price)
                        room_types[room_type]['count'] += 1
            
            result = list(room_types.values())
            logger.info(f"✅ Retrieved {len(result)} room types with pricing")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error getting room types and pricing: {e}")
            return []

    def get_room_availability_for_date(self, check_date: date) -> List[Dict[str, Any]]:
        """Check room availability for a specific date using room_availability table"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('room_availability').select('*, rooms(*)').eq('date', check_date.isoformat()).eq('is_available', True).execute()
            available_rooms = response.data
            
            logger.info(f"✅ Retrieved {len(available_rooms)} available rooms for {check_date}")
            return available_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting room availability for {check_date}: {e}")
            return []

    def update_room_status(self, room_number: str, status: str) -> bool:
        """Update room status by room number (Available, Occupied, Maintenance, etc.)"""
        try:
            if not self.supabase:
                return False
                
            # Valid statuses based on common hotel operations
            valid_statuses = ['Available', 'Occupied', 'Maintenance', 'Cleaning', 'Out of Order']
            
            if status not in valid_statuses:
                logger.warning(f"⚠️ Invalid status: {status}. Valid statuses: {valid_statuses}")
                return False
                
            response = self.supabase.table('rooms').update({'status': status}).eq('room_number', room_number).execute()
            
            if response.data:
                logger.info(f"✅ Updated room {room_number} status to {status}")
                return True
            else:
                logger.warning(f"⚠️ Failed to update room {room_number} status")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error updating room {room_number} status: {e}")
            return False

    def get_rooms_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get all rooms with a specific status"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('status', status).execute()
            rooms = response.data
            
            logger.info(f"✅ Retrieved {len(rooms)} rooms with status {status}")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms by status {status}: {e}")
            return []

    def get_rooms_by_price_range(self, min_price: float, max_price: float) -> List[Dict[str, Any]]:
        """Get rooms within a specific price range"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').gte('price_per_night', min_price).lte('price_per_night', max_price).execute()
            rooms = response.data
            
            logger.info(f"✅ Retrieved {len(rooms)} rooms in price range ${min_price}-${max_price}")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms by price range: {e}")
            return []


# Create global instance
room_tools = RoomTools()

# Export individual functions for direct use by agent
def get_all_rooms() -> List[Dict[str, Any]]:
    """Get all rooms in the hotel"""
    return room_tools.get_all_rooms()

def get_available_rooms(check_in: date, check_out: date, guests: int = 1) -> List[Dict[str, Any]]:
    """Get available rooms for specific dates"""
    return room_tools.get_available_rooms(check_in, check_out, guests)

def get_room_by_number(room_number: str) -> Optional[Dict[str, Any]]:
    """Get room details by room number"""
    return room_tools.get_room_by_number(room_number)

def get_rooms_by_type(room_type: str) -> List[Dict[str, Any]]:
    """Get all rooms of a specific type"""
    return room_tools.get_rooms_by_type(room_type)

def get_rooms_by_floor(floor: int) -> List[Dict[str, Any]]:
    """Get all rooms on a specific floor"""
    return room_tools.get_rooms_by_floor(floor)

def get_rooms_by_view(view_type: str) -> List[Dict[str, Any]]:
    """Get all rooms with a specific view type"""
    return room_tools.get_rooms_by_view(view_type)

def get_room_types_and_pricing() -> List[Dict[str, Any]]:
    """Get room types with pricing"""
    return room_tools.get_room_types_and_pricing()

def get_rooms_by_status(status: str) -> List[Dict[str, Any]]:
    """Get rooms by status"""
    return room_tools.get_rooms_by_status(status)

def update_room_status(room_number: str, status: str) -> bool:
    """Update room status"""
    return room_tools.update_room_status(room_number, status)