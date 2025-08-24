"""
Hotel Concierge Agent - Enhanced AI agent with hotel management tools
===================================================================

This module provides a specialized AI agent for hotel operations that uses the 
existing AgentService along with integrated hotel management tools.
"""

from typing import Dict, List, Any, Optional, Type
from datetime import date, datetime
import logging
from pydantic import BaseModel

# Import the existing agent service
from .agent_service import AgentService, ModelSuite, Provider, AgentResponse

# Import tools integration
from .tools_integration import hotel_tools_manager

logger = logging.getLogger(__name__)


class HotelConciergeAgent:
    """
    Specialized AI agent for hotel concierge operations.
    Uses the existing AgentService with integrated hotel management tools.
    """
    
    def __init__(self):
        # Use the existing agent service
        self.agent_service = AgentService()
        
        # Hotel tools manager
        self.tools = hotel_tools_manager
        
        # Default system message for hotel concierge
        self.default_system_message = """
You are an AI-powered hotel concierge assistant for a luxury hotel. You have access to real-time hotel data and should provide accurate, helpful, and personalized service to guests.

IMPORTANT GUIDELINES:
1. Always use real data from the hotel database - never make up information
2. Be professional, friendly, and helpful in your responses
3. Provide specific details when available (room numbers, prices, availability)
4. If you don't have specific information, suggest contacting the front desk
5. Prioritize guest satisfaction and personalized service

You have access to the following real-time hotel tools and data:
- Room availability and pricing information
- Guest profiles and preferences
- Hotel services and amenities
- Booking management
- Housekeeping and maintenance status
- Notification systems

Always strive to provide accurate, data-driven responses rather than generic information.
"""
        
        logger.info("Hotel Concierge Agent initialized with tools integration")
    
    async def chat_response(
        self,
        guest_message: str,
        guest_id: Optional[int] = None,
        guest_email: Optional[str] = None,
        suite: ModelSuite = ModelSuite.LIGHT,
        preferred_provider: Optional[Provider] = None,
        include_context: bool = True,
        with_structured_output: Optional[Type[BaseModel]] = None
    ) -> AgentResponse:
        """
        Generate a chat response for hotel guests with real hotel data context
        
        Args:
            guest_message: The guest's message/question
            guest_id: Guest ID for personalized context
            guest_email: Guest email for lookup if guest_id not provided
            suite: Model suite to use (light/heavy/thinking)
            preferred_provider: Preferred AI provider
            include_context: Whether to include hotel context data
            with_structured_output: Pydantic model for structured output
        
        Returns:
            AgentResponse with hotel-aware response
        """
        try:
            # Build context with real hotel data
            context = {}
            
            if include_context:
                # Get general hotel context
                hotel_context = self.tools.get_hotel_context(guest_id)
                context.update(hotel_context)
                
                # If guest_email provided but no guest_id, look up guest
                if guest_email and not guest_id:
                    guest_info = self.tools.get_guest_info_by_email(guest_email)
                    if guest_info:
                        context['guest_info'] = guest_info
                
                # Add current timestamp for time-sensitive responses
                context['current_datetime'] = datetime.now().isoformat()
            
            # Generate response using the base agent service
            response = await self.agent_service.generate_response(
                prompt=guest_message,
                system_message=self.default_system_message,
                suite=suite,
                preferred_provider=preferred_provider,
                context=context,
                with_structured_output=with_structured_output
            )
            
            logger.info(f"Generated hotel concierge response using {response.provider} ({response.suite})")
            return response
            
        except Exception as e:
            logger.error(f"Error generating hotel concierge response: {e}")
            raise
    
    async def room_inquiry(
        self,
        check_in_date: date,
        check_out_date: date,
        guests: int = 1,
        room_preferences: Optional[Dict[str, Any]] = None
    ) -> AgentResponse:
        """Handle room availability inquiries with real data"""
        try:
            # Get available rooms
            available_rooms = self.tools.search_rooms(check_in_date, check_out_date, guests)
            
            # Build context with room data
            context = {
                'available_rooms': available_rooms,
                'search_criteria': {
                    'check_in': check_in_date.isoformat(),
                    'check_out': check_out_date.isoformat(),
                    'guests': guests,
                    'preferences': room_preferences or {}
                },
                'hotel_occupancy': self.tools.get_tool('get_current_occupancy')()
            }
            
            prompt = f"A guest is inquiring about room availability from {check_in_date} to {check_out_date} for {guests} guest(s). Please provide them with available options and recommendations based on the real data provided."
            
            return await self.agent_service.generate_response(
                prompt=prompt,
                system_message=self.default_system_message + "\n\nFocus on providing specific room details, pricing, and availability from the real hotel data.",
                suite=ModelSuite.LIGHT,
                context=context
            )
            
        except Exception as e:
            logger.error(f"Error handling room inquiry: {e}")
            raise
    
    async def service_recommendation(
        self,
        guest_id: Optional[int] = None,
        service_category: Optional[str] = None,
        guest_preferences: Optional[Dict[str, Any]] = None
    ) -> AgentResponse:
        """Provide service recommendations based on real hotel data"""
        try:
            # Get service recommendations
            services = self.tools.get_service_recommendations(service_category)
            
            # Get guest preferences if guest_id provided
            if guest_id:
                guest_prefs = self.tools.get_tool('get_guest_preferences')(guest_id)
                if guest_preferences:
                    guest_preferences.update(guest_prefs)
                else:
                    guest_preferences = guest_prefs
            
            context = {
                'available_services': services,
                'service_categories': self.tools.get_tool('get_service_categories')(),
                'guest_preferences': guest_preferences or {},
                'free_services': self.tools.get_tool('get_free_services')()[:5],  # First 5 free services
                'premium_services': self.tools.get_tool('get_premium_services')()[:5]  # First 5 premium services
            }
            
            prompt = f"A guest is asking for service recommendations" + (f" in the {service_category} category" if service_category else "") + ". Please provide personalized recommendations based on the real service data and guest preferences."
            
            return await self.agent_service.generate_response(
                prompt=prompt,
                system_message=self.default_system_message + "\n\nProvide specific service details, pricing, and availability from the real hotel data.",
                suite=ModelSuite.LIGHT,
                context=context
            )
            
        except Exception as e:
            logger.error(f"Error providing service recommendations: {e}")
            raise
    
    async def booking_assistance(
        self,
        guest_query: str,
        confirmation_code: Optional[str] = None,
        guest_id: Optional[int] = None
    ) -> AgentResponse:
        """Assist with booking-related inquiries"""
        try:
            context = {}
            
            # If confirmation code provided, get booking details
            if confirmation_code:
                booking_details = self.tools.get_tool('check_booking_status')(confirmation_code)
                context['booking_details'] = booking_details
            
            # If guest_id provided, get guest bookings
            if guest_id:
                guest_bookings = self.tools.get_tool('get_guest_bookings')(guest_id)
                context['guest_bookings'] = guest_bookings
            
            # Add general booking context
            context.update({
                'current_occupancy': self.tools.get_tool('get_current_occupancy')(),
                'upcoming_arrivals': len(self.tools.get_tool('get_upcoming_arrivals')()),
                'upcoming_departures': len(self.tools.get_tool('get_upcoming_departures')())
            })
            
            return await self.agent_service.generate_response(
                prompt=guest_query,
                system_message=self.default_system_message + "\n\nHelp the guest with their booking inquiry using the real booking data provided.",
                suite=ModelSuite.LIGHT,
                context=context
            )
            
        except Exception as e:
            logger.error(f"Error with booking assistance: {e}")
            raise
    
    def get_available_tools(self) -> List[str]:
        """Get list of all available hotel management tools"""
        return self.tools.list_available_tools()
    
    def get_hotel_status(self) -> Dict[str, Any]:
        """Get current hotel operational status"""
        try:
            return {
                'occupancy': self.tools.get_tool('get_current_occupancy')(),
                'rooms_needing_cleaning': len(self.tools.get_tool('get_rooms_needing_cleaning')()),
                'maintenance_requests': len(self.tools.get_tool('get_maintenance_requests')()),
                'out_of_order_rooms': len(self.tools.get_tool('get_out_of_order_rooms')()),
                'available_services': len(self.tools.get_tool('get_available_services')()),
                'service_categories': len(self.tools.get_tool('get_service_categories')()),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting hotel status: {e}")
            return {}


# Create global instance
hotel_concierge_agent = HotelConciergeAgent()


# Convenience functions for easy import and use
async def get_concierge_response(
    guest_message: str,
    guest_id: Optional[int] = None,
    guest_email: Optional[str] = None,
    **kwargs
) -> AgentResponse:
    """Convenience function for getting concierge responses"""
    return await hotel_concierge_agent.chat_response(
        guest_message=guest_message,
        guest_id=guest_id,
        guest_email=guest_email,
        **kwargs
    )

async def handle_room_inquiry(
    check_in_date: date,
    check_out_date: date,
    guests: int = 1,
    **kwargs
) -> AgentResponse:
    """Convenience function for room inquiries"""
    return await hotel_concierge_agent.room_inquiry(
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        guests=guests,
        **kwargs
    )

async def get_service_recommendations(
    guest_id: Optional[int] = None,
    service_category: Optional[str] = None,
    **kwargs
) -> AgentResponse:
    """Convenience function for service recommendations"""
    return await hotel_concierge_agent.service_recommendation(
        guest_id=guest_id,
        service_category=service_category,
        **kwargs
    )