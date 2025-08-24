"""
Tools Integration for AI Agent Service
=====================================

This module integrates the hotel management tools with the AI Agent Service,
providing real-time access to hotel data for more accurate responses.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import date

# Import all the tools
from .tools.booking_tools import (
    get_all_bookings, check_booking_status, get_guest_bookings,
    get_current_occupancy, get_upcoming_arrivals, get_upcoming_departures,
    get_todays_checkouts, get_todays_checkins, create_new_booking,
    update_booking_status, update_payment_status, cancel_booking,
    check_room_availability
)
from .tools.guest_tools import (
    get_all_guests, get_guest_by_id, get_guest_by_email,
    search_guests_by_name, get_guest_preferences, get_guest_current_stay,
    get_guest_feedback, get_guest_total_spent
)
from .tools.room_tools import (
    get_all_rooms, get_available_rooms, get_room_by_number,
    get_rooms_by_type, get_room_types_and_pricing, get_rooms_by_floor,
    get_rooms_by_view, get_rooms_by_status, update_room_status
)
from .tools.service_tools import (
    get_all_services, get_services_by_category, get_service_by_id,
    search_services_by_name, get_available_services, get_free_services,
    get_service_categories, get_active_services, get_todays_service_bookings,
    get_services_requiring_booking
)
from .tools.housekeeping_tools import (
    get_all_room_status, get_rooms_needing_cleaning,
    get_maintenance_requests, get_out_of_order_rooms,
    get_rooms_by_status as get_rooms_by_housekeeping_status, # Alias to avoid name conflict
    get_rooms_under_maintenance, get_floor_status_summary,
    update_room_status as update_room_status_by_housekeeping # Alias to avoid name conflict
)
from .tools.notification_tools import (
    send_notification, send_service_notification, send_maintenance_alert,
    get_notification_history, NotificationType, NotificationChannel
)

logger = logging.getLogger(__name__)


class HotelToolsManager:
    """Manager class for all hotel management tools"""
    
    def __init__(self):
        self.available_tools = {
            # Booking Tools
            'get_all_bookings': get_all_bookings,
            'check_booking_status': check_booking_status,
            'get_guest_bookings': get_guest_bookings,
            'get_current_occupancy': get_current_occupancy,
            'get_upcoming_arrivals': get_upcoming_arrivals,
            'get_upcoming_departures': get_upcoming_departures,
            'get_todays_checkouts': get_todays_checkouts,
            'get_todays_checkins': get_todays_checkins,
            'create_new_booking': create_new_booking,
            'update_booking_status': update_booking_status,
            'update_payment_status': update_payment_status,
            'cancel_booking': cancel_booking,
            'check_room_availability': check_room_availability,
            
            # Guest Tools
            'get_all_guests': get_all_guests,
            'get_guest_by_id': get_guest_by_id,
            'get_guest_by_email': get_guest_by_email,
            'search_guests_by_name': search_guests_by_name,
            'get_guest_preferences': get_guest_preferences,
            'get_guest_current_stay': get_guest_current_stay,
            'get_guest_feedback': get_guest_feedback,
            'get_guest_total_spent': get_guest_total_spent,
            
            # Room Tools
            'get_all_rooms': get_all_rooms,
            'get_available_rooms': get_available_rooms,
            'get_room_by_number': get_room_by_number,
            'get_rooms_by_type': get_rooms_by_type,
            'get_rooms_by_floor': get_rooms_by_floor,
            'get_rooms_by_view': get_rooms_by_view,
            'get_rooms_by_status': get_rooms_by_status,
            'get_room_types_and_pricing': get_room_types_and_pricing,
            'update_room_status': update_room_status,

            # Service Tools
            'get_all_services': get_all_services,
            'get_active_services': get_active_services,
            'get_services_by_category': get_services_by_category,
            'get_service_by_id': get_service_by_id,
            'search_services_by_name': search_services_by_name,
            'get_available_services': get_available_services,
            'get_free_services': get_free_services,
            'get_service_categories': get_service_categories,
            'get_todays_service_bookings': get_todays_service_bookings,
            'get_services_requiring_booking': get_services_requiring_booking,
            
            # Housekeeping Tools
            'get_all_room_status': get_all_room_status,
            'get_rooms_needing_cleaning': get_rooms_needing_cleaning,
            'get_maintenance_requests': get_maintenance_requests,
            'get_out_of_order_rooms': get_out_of_order_rooms,
            'get_rooms_under_maintenance': get_rooms_under_maintenance,
            'get_floor_status_summary': get_floor_status_summary,
            'get_rooms_by_housekeeping_status': get_rooms_by_housekeeping_status,
            'update_room_status_by_housekeeping': update_room_status_by_housekeeping,
            
            # Notification Tools
            'send_notification': send_notification,
            'send_service_notification': send_service_notification,
            'send_maintenance_alert': send_maintenance_alert,
            'get_notification_history': get_notification_history,
        }
        
        logger.info(f"Hotel Tools Manager initialized with {len(self.available_tools)} tools")
    
    def get_tool(self, tool_name: str):
        """Get a specific tool function"""
        return self.available_tools.get(tool_name)
    
    def list_available_tools(self) -> List[str]:
        """Get list of all available tool names"""
        return list(self.available_tools.keys())
    
    def get_hotel_context(self, guest_id: Optional[str] = None) -> Dict[str, Any]:
        """Get comprehensive hotel context for AI agent"""
        try:
            context = {
                'current_occupancy': get_current_occupancy(),
                'room_types_and_pricing': get_room_types_and_pricing(),
                'service_categories': get_service_categories(),
                'available_services': get_available_services()[:10],  # Limit to first 10 services
                'upcoming_arrivals': len(get_upcoming_arrivals()),
                'upcoming_departures': len(get_upcoming_departures()),
            }
            
            # Add guest-specific context if guest_id provided
            if guest_id:
                guest_info = get_guest_by_id(guest_id)
                if guest_info:
                    context['guest_info'] = {
                        'name': guest_info.get('full_name', 'Unknown'),
                        'email': guest_info.get('email'),
                        'preferences': get_guest_preferences(guest_id)
                    }
                    context['current_stay'] = get_guest_current_stay(guest_id)
                    context['guest_bookings'] = get_guest_bookings(guest_id)
            
            logger.info(f"Generated hotel context with {len(context)} elements")
            return context
            
        except Exception as e:
            logger.error(f"Error generating hotel context: {e}")
            return {}
    
    def search_rooms(self, check_in: date, check_out: date, guests: int = 1) -> List[Dict[str, Any]]:
        """Search for available rooms with detailed information"""
        try:
            available_rooms = get_available_rooms(check_in, check_out, guests)
            logger.info(f"Found {len(available_rooms)} available rooms for {check_in} to {check_out}")
            return available_rooms
        except Exception as e:
            logger.error(f"Error searching rooms: {e}")
            return []
    
    def get_guest_info_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive guest information by email"""
        try:
            guest = get_guest_by_email(email)
            if guest:
                guest_id = guest.get('id')
                return {
                    'guest_details': guest,
                    'preferences': get_guest_preferences(guest_id),
                    'current_stay': get_guest_current_stay(guest_id),
                    'booking_history': get_guest_bookings(guest_id),
                    'total_spent': get_guest_total_spent(guest_id)
                }
            return None
        except Exception as e:
            logger.error(f"Error getting guest info by email {email}: {e}")
            return None
    
    def get_service_recommendations(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get service recommendations, optionally filtered by category"""
        try:
            if category:
                services = get_services_by_category(category)
            else:
                services = get_available_services()
            
            # Sort by popularity if available, otherwise return first 10
            return services[:10]
        except Exception as e:
            logger.error(f"Error getting service recommendations: {e}")
            return []
    
    def create_booking_with_validation(
        self,
        guest_email: str,
        room_number: str,
        check_in: date,
        check_out: date,
        adults: int = 1,
        children: int = 0,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new booking with full validation and pricing"""
        try:
            # Get guest by email
            guest_info = get_guest_by_email(guest_email)
            if not guest_info:
                return {
                    'success': False,
                    'error': f'Guest with email {guest_email} not found'
                }
            
            # Get room by number
            from .tools.room_tools import get_room_by_number, get_room_types_and_pricing
            room_info = get_room_by_number(room_number)
            if not room_info:
                return {
                    'success': False,
                    'error': f'Room {room_number} not found'
                }
            
            room_id = room_info['id']
            guest_id = guest_info['id']
            
            # Check room availability
            if not check_room_availability(room_id, check_in, check_out):
                return {
                    'success': False,
                    'error': f'Room {room_number} is not available for {check_in} to {check_out}'
                }
            
            # Calculate pricing
            nights = (check_out - check_in).days
            room_pricing = get_room_types_and_pricing()
            room_rate = 150.0  # Default rate
            
            for pricing in room_pricing:
                if pricing['type'] == room_info.get('type'):
                    room_rate = float(pricing['base_price'])
                    break
            
            total_amount = room_rate * nights
            
            # Create the booking
            booking_result = create_new_booking(
                guest_id=guest_id,
                room_id=room_id,
                check_in=check_in,
                check_out=check_out,
                adults=adults,
                children=children,
                total_amount=total_amount,
                special_requests=special_requests
            )
            
            if booking_result:
                return {
                    'success': True,
                    'booking': booking_result,
                    'details': {
                        'guest_name': guest_info.get('full_name'),
                        'room_number': room_number,
                        'nights': nights,
                        'rate_per_night': room_rate,
                        'total_amount': total_amount,
                        'confirmation_code': booking_result.get('confirmation_code')
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to create booking in database'
                }
                
        except Exception as e:
            logger.error(f"Error creating booking with validation: {e}")
            return {
                'success': False,
                'error': f'Booking creation failed: {str(e)}'
            }


# Global tools manager instance
hotel_tools_manager = HotelToolsManager()


def get_tools_for_agent() -> Dict[str, Any]:
    """Get tools formatted for AI agent consumption"""
    return {
        'tools_manager': hotel_tools_manager,
        'available_tools': hotel_tools_manager.list_available_tools(),
        'context_generator': hotel_tools_manager.get_hotel_context,
        'room_search': hotel_tools_manager.search_rooms,
        'guest_lookup': hotel_tools_manager.get_guest_info_by_email,
        'service_recommendations': hotel_tools_manager.get_service_recommendations,
        'create_booking': hotel_tools_manager.create_booking_with_validation
    }