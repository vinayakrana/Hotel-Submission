"""
Housekeeping Tools for AI Agent
===============================

This module provides housekeeping-related tools for the AI agent to access room status and maintenance data.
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


class HousekeepingTools:
    """Housekeeping management tools for AI agent"""
    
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

    def get_all_room_status(self) -> List[Dict[str, Any]]:
        """Get status of all rooms"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('id, room_number, room_type, status, floor').execute()
            room_status = response.data
            
            logger.info(f"✅ Retrieved status for {len(room_status)} rooms")
            return room_status
            
        except Exception as e:
            logger.error(f"❌ Error getting room status: {e}")
            return []

    def get_rooms_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get rooms with a specific status"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('status', status).execute()
            rooms = response.data
            
            logger.info(f"✅ Found {len(rooms)} rooms with status '{status}'")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms with status {status}: {e}")
            return []

    def get_rooms_needing_cleaning(self) -> List[Dict[str, Any]]:
        """Get rooms that need cleaning (based on status)"""
        try:
            if not self.supabase:
                return []
                
            # Common statuses that indicate need for cleaning
            cleaning_statuses = ['Cleaning', 'Dirty', 'Check-out']
            
            response = self.supabase.table('rooms').select('*').in_('status', cleaning_statuses).execute()
            rooms_needing_cleaning = response.data
            
            logger.info(f"✅ Found {len(rooms_needing_cleaning)} rooms needing cleaning")
            return rooms_needing_cleaning
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms needing cleaning: {e}")
            return []

    def get_maintenance_requests(self) -> List[Dict[str, Any]]:
        """Get active maintenance requests"""
        try:
            if not self.supabase:
                return []
                
            # Get maintenance requests from maintenance_requests table
            response = self.supabase.table('maintenance_requests').select('*, rooms(*)').in_('status', ['pending', 'in_progress', 'open']).order('created_at', desc=False).execute()
            requests = response.data
            
            logger.info(f"✅ Retrieved {len(requests)} active maintenance requests")
            return requests
            
        except Exception as e:
            logger.error(f"❌ Error getting maintenance requests: {e}")
            return []

    def get_maintenance_requests_by_type(self, request_type: str) -> List[Dict[str, Any]]:
        """Get maintenance requests by type"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('maintenance_requests').select('*, rooms(*)').eq('request_type', request_type).execute()
            requests = response.data
            
            logger.info(f"✅ Retrieved {len(requests)} maintenance requests of type {request_type}")
            return requests
            
        except Exception as e:
            logger.error(f"❌ Error getting maintenance requests by type: {e}")
            return []

    def get_maintenance_requests_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get maintenance requests by status"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('maintenance_requests').select('*, rooms(*)').eq('status', status).execute()
            requests = response.data
            
            logger.info(f"✅ Retrieved {len(requests)} maintenance requests with status {status}")
            return requests
            
        except Exception as e:
            logger.error(f"❌ Error getting maintenance requests by status: {e}")
            return []

    def get_rooms_under_maintenance(self) -> List[Dict[str, Any]]:
        """Get rooms that are currently under maintenance"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('status', 'Maintenance').execute()
            maintenance_rooms = response.data
            
            logger.info(f"✅ Found {len(maintenance_rooms)} rooms under maintenance")
            return maintenance_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms under maintenance: {e}")
            return []

    def get_out_of_order_rooms(self) -> List[Dict[str, Any]]:
        """Get rooms that are out of order"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('status', 'Out of Order').execute()
            ooo_rooms = response.data
            
            logger.info(f"✅ Found {len(ooo_rooms)} out of order rooms")
            return ooo_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting out of order rooms: {e}")
            return []

    def get_available_rooms(self) -> List[Dict[str, Any]]:
        """Get rooms that are available and ready"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('status', 'Available').execute()
            available_rooms = response.data
            
            logger.info(f"✅ Found {len(available_rooms)} available rooms")
            return available_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting available rooms: {e}")
            return []

    def get_occupied_rooms(self) -> List[Dict[str, Any]]:
        """Get rooms that are currently occupied"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('status', 'Occupied').execute()
            occupied_rooms = response.data
            
            logger.info(f"✅ Found {len(occupied_rooms)} occupied rooms")
            return occupied_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting occupied rooms: {e}")
            return []

    def get_rooms_by_floor(self, floor: int) -> List[Dict[str, Any]]:
        """Get all rooms on a specific floor with their status"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('*').eq('floor', floor).order('room_number').execute()
            floor_rooms = response.data
            
            logger.info(f"✅ Retrieved {len(floor_rooms)} rooms on floor {floor}")
            return floor_rooms
            
        except Exception as e:
            logger.error(f"❌ Error getting rooms on floor {floor}: {e}")
            return []

    def get_floor_status_summary(self) -> List[Dict[str, Any]]:
        """Get room status summary by floor"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('rooms').select('floor, status').execute()
            rooms = response.data
            
            # Group by floor and count statuses
            floor_summary = {}
            for room in rooms:
                floor = room.get('floor')
                status = room.get('status', 'Unknown')
                
                if floor not in floor_summary:
                    floor_summary[floor] = {
                        'floor': floor,
                        'total_rooms': 0,
                        'available': 0,
                        'occupied': 0,
                        'cleaning': 0,
                        'maintenance': 0,
                        'out_of_order': 0,
                        'other': 0
                    }
                
                floor_summary[floor]['total_rooms'] += 1
                
                # Categorize status
                if status == 'Available':
                    floor_summary[floor]['available'] += 1
                elif status == 'Occupied':
                    floor_summary[floor]['occupied'] += 1
                elif status in ['Cleaning', 'Dirty']:
                    floor_summary[floor]['cleaning'] += 1
                elif status == 'Maintenance':
                    floor_summary[floor]['maintenance'] += 1
                elif status == 'Out of Order':
                    floor_summary[floor]['out_of_order'] += 1
                else:
                    floor_summary[floor]['other'] += 1
            
            result = list(floor_summary.values())
            result.sort(key=lambda x: x['floor'])
            
            logger.info(f"✅ Generated status summary for {len(result)} floors")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error getting floor status summary: {e}")
            return []

    def update_room_status(self, room_number: str, new_status: str) -> bool:
        """Update the status of a room"""
        try:
            if not self.supabase:
                return False
                
            valid_statuses = ['Available', 'Occupied', 'Cleaning', 'Dirty', 'Maintenance', 'Out of Order']
            
            if new_status not in valid_statuses:
                logger.warning(f"⚠️ Invalid status: {new_status}. Valid statuses: {valid_statuses}")
                return False
                
            response = self.supabase.table('rooms').update({'status': new_status}).eq('room_number', room_number).execute()
            
            if response.data:
                logger.info(f"✅ Updated room {room_number} status to {new_status}")
                return True
            else:
                logger.warning(f"⚠️ Failed to update room {room_number} status")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error updating room {room_number} status: {e}")
            return False

    def create_maintenance_request(self, room_id: str, request_type: str, description: str = None) -> Optional[Dict[str, Any]]:
        """Create a new maintenance request"""
        try:
            if not self.supabase:
                return None
                
            import uuid
            
            request_data = {
                'id': str(uuid.uuid4()),
                'room_id': room_id,
                'request_type': request_type,
                'status': 'pending',
                'created_at': datetime.utcnow().isoformat()
            }
            
            if description:
                request_data['description'] = description
                
            response = self.supabase.table('maintenance_requests').insert(request_data).execute()
            
            if response.data:
                logger.info(f"✅ Created maintenance request for room {room_id}")
                return response.data[0]
            else:
                logger.warning(f"⚠️ Failed to create maintenance request")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error creating maintenance request: {e}")
            return None

    def get_recent_maintenance_requests(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get maintenance requests from the last N days"""
        try:
            if not self.supabase:
                return []
            
            cutoff_date = (datetime.utcnow() - timedelta(days=days)).isoformat()
            
            response = self.supabase.table('maintenance_requests').select('*, rooms(*)').gte('created_at', cutoff_date).order('created_at', desc=True).execute()
            requests = response.data
            
            logger.info(f"✅ Retrieved {len(requests)} maintenance requests from last {days} days")
            return requests
            
        except Exception as e:
            logger.error(f"❌ Error getting recent maintenance requests: {e}")
            return []


# Create global instance
housekeeping_tools = HousekeepingTools()

# Export individual functions for direct use by agent
def get_all_room_status() -> List[Dict[str, Any]]:
    """Get status of all rooms"""
    return housekeeping_tools.get_all_room_status()

def get_rooms_by_status(status: str) -> List[Dict[str, Any]]:
    """Get rooms by status"""
    return housekeeping_tools.get_rooms_by_status(status)

def get_rooms_needing_cleaning() -> List[Dict[str, Any]]:
    """Get rooms needing cleaning"""
    return housekeeping_tools.get_rooms_needing_cleaning()

def get_maintenance_requests() -> List[Dict[str, Any]]:
    """Get maintenance requests"""
    return housekeeping_tools.get_maintenance_requests()

def get_out_of_order_rooms() -> List[Dict[str, Any]]:
    """Get out of order rooms"""
    return housekeeping_tools.get_out_of_order_rooms()

def get_rooms_under_maintenance() -> List[Dict[str, Any]]:
    """Get rooms under maintenance"""
    return housekeeping_tools.get_rooms_under_maintenance()

def get_floor_status_summary() -> List[Dict[str, Any]]:
    """Get room status summary by floor"""
    return housekeeping_tools.get_floor_status_summary()

def update_room_status(room_number: str, new_status: str) -> bool:
    """Update room status"""
    return housekeeping_tools.update_room_status(room_number, new_status)