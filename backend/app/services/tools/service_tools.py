"""
Service Tools for AI Agent
==========================

This module provides hotel service-related tools for the AI agent to access real service data.
All service information comes from the Supabase database.
"""

import os
from datetime import datetime, date, time
from typing import List, Dict, Optional, Any
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()
logger = logging.getLogger(__name__)


class ServiceTools:
    """Hotel service management tools for AI agent"""
    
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

    def get_all_services(self) -> List[Dict[str, Any]]:
        """Get all hotel services"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} services from database")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting all services: {e}")
            return []

    def get_active_services(self) -> List[Dict[str, Any]]:
        """Get all active services"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} active services")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting active services: {e}")
            return []

    def get_services_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get services by category (spa, restaurant, transport, etc.)"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').eq('category', category).eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} services in category {category}")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting services by category {category}: {e}")
            return []

    def get_service_by_id(self, service_id: str) -> Optional[Dict[str, Any]]:
        """Get specific service details by ID"""
        try:
            if not self.supabase:
                return None
                
            response = self.supabase.table('services').select('*').eq('id', service_id).execute()
            
            if response.data:
                service = response.data[0]
                logger.info(f"✅ Retrieved service {service_id} details")
                return service
            else:
                logger.warning(f"⚠️ Service {service_id} not found")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting service {service_id}: {e}")
            return None

    def search_services_by_name(self, name: str) -> List[Dict[str, Any]]:
        """Search services by name (partial match)"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').ilike('name', f'%{name}%').execute()
            services = response.data
            
            logger.info(f"✅ Found {len(services)} services matching '{name}'")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error searching services by name {name}: {e}")
            return []

    def get_available_services(self) -> List[Dict[str, Any]]:
        """Get all currently available services"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').eq('availability', True).eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} available services")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting available services: {e}")
            return []

    def get_services_requiring_booking(self) -> List[Dict[str, Any]]:
        """Get services that require advance booking"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').eq('requires_booking', True).eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} services requiring booking")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting services requiring booking: {e}")
            return []

    def get_services_by_location(self, location: str) -> List[Dict[str, Any]]:
        """Get services available at a specific location"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').eq('location', location).eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} services at location {location}")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting services by location {location}: {e}")
            return []

    def get_services_by_price_range(self, min_price: float = 0, max_price: float = float('inf')) -> List[Dict[str, Any]]:
        """Get services within a specific price range"""
        try:
            if not self.supabase:
                return []
                
            query = self.supabase.table('services').select('*').gte('price', min_price)
            
            # Handle infinity case
            if max_price != float('inf'):
                query = query.lte('price', max_price)
                
            response = query.eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} services in price range ${min_price}-${max_price}")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting services by price range: {e}")
            return []

    def get_free_services(self) -> List[Dict[str, Any]]:
        """Get complimentary services"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').eq('price', 0).eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} complimentary services")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting free services: {e}")
            return []

    def get_service_categories(self) -> List[str]:
        """Get all unique service categories"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('category').eq('is_active', True).execute()
            
            # Extract unique categories
            categories = list(set([service['category'] for service in response.data if service.get('category')]))
            categories.sort()
            
            logger.info(f"✅ Retrieved {len(categories)} service categories")
            return categories
            
        except Exception as e:
            logger.error(f"❌ Error getting service categories: {e}")
            return []

    def get_service_bookings(self, service_id: str, booking_date: date = None) -> List[Dict[str, Any]]:
        """Get bookings for a specific service"""
        try:
            if not self.supabase:
                return []
                
            query = self.supabase.table('service_bookings').select('*, guests(*), services(*)').eq('service_id', service_id)
            
            if booking_date:
                query = query.eq('booking_date', booking_date.isoformat())
                
            response = query.execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} bookings for service {service_id}")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting service bookings: {e}")
            return []

    def get_guest_service_bookings(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get all service bookings for a guest"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('service_bookings').select('*, services(*)').eq('guest_id', guest_id).order('booking_date', desc=True).execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} service bookings for guest {guest_id}")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting guest service bookings: {e}")
            return []

    def get_todays_service_bookings(self) -> List[Dict[str, Any]]:
        """Get all service bookings for today"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            
            response = self.supabase.table('service_bookings').select('*, guests(*), services(*)').eq('booking_date', today.isoformat()).order('booking_time').execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} service bookings for today")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting today's service bookings: {e}")
            return []

    def get_upcoming_service_bookings(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """Get upcoming service bookings"""
        try:
            if not self.supabase:
                return []
            
            today = date.today()
            end_date = today + timedelta(days=days_ahead)
            
            response = self.supabase.table('service_bookings').select('*, guests(*), services(*)').gte('booking_date', today.isoformat()).lte('booking_date', end_date.isoformat()).order('booking_date', 'booking_time').execute()
            bookings = response.data
            
            logger.info(f"✅ Retrieved {len(bookings)} upcoming service bookings")
            return bookings
            
        except Exception as e:
            logger.error(f"❌ Error getting upcoming service bookings: {e}")
            return []

    def get_services_by_duration(self, max_duration_minutes: int) -> List[Dict[str, Any]]:
        """Get services that can be completed within specified duration"""
        try:
            if not self.supabase:
                return []
                
            response = self.supabase.table('services').select('*').lte('duration_minutes', max_duration_minutes).eq('is_active', True).execute()
            services = response.data
            
            logger.info(f"✅ Retrieved {len(services)} services under {max_duration_minutes} minutes")
            return services
            
        except Exception as e:
            logger.error(f"❌ Error getting services by duration: {e}")
            return []


# Create global instance
service_tools = ServiceTools()

# Export individual functions for direct use by agent
def get_all_services() -> List[Dict[str, Any]]:
    """Get all hotel services"""
    return service_tools.get_all_services()

def get_active_services() -> List[Dict[str, Any]]:
    """Get active services"""
    return service_tools.get_active_services()

def get_services_by_category(category: str) -> List[Dict[str, Any]]:
    """Get services by category"""
    return service_tools.get_services_by_category(category)

def get_service_by_id(service_id: str) -> Optional[Dict[str, Any]]:
    """Get service by ID"""
    return service_tools.get_service_by_id(service_id)

def search_services_by_name(name: str) -> List[Dict[str, Any]]:
    """Search services by name"""
    return service_tools.search_services_by_name(name)

def get_available_services() -> List[Dict[str, Any]]:
    """Get available services"""
    return service_tools.get_available_services()

def get_free_services() -> List[Dict[str, Any]]:
    """Get complimentary services"""
    return service_tools.get_free_services()

def get_service_categories() -> List[str]:
    """Get service categories"""
    return service_tools.get_service_categories()

def get_todays_service_bookings() -> List[Dict[str, Any]]:
    """Get today's service bookings"""
    return service_tools.get_todays_service_bookings()

def get_services_requiring_booking() -> List[Dict[str, Any]]:
    """Get services that require booking"""
    return service_tools.get_services_requiring_booking()