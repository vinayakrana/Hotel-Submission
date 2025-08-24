"""
Database configuration - Updated to use Supabase instead of SQLModel
"""

import os
import logging
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Database manager for Supabase connection"""
    
    def __init__(self):
        self.supabase: Client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Supabase client"""
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if not supabase_url or not supabase_key:
                logger.error("❌ Missing Supabase credentials in environment variables")
                return
                
            self.supabase = create_client(supabase_url, supabase_key)
            logger.info("✅ Supabase client initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Error initializing Supabase client: {e}")
    
    def get_client(self) -> Client:
        """Get Supabase client instance"""
        return self.supabase
    
    def is_connected(self) -> bool:
        """Check if database connection is active"""
        try:
            if not self.supabase:
                return False
            
            # Test connection with a simple query
            response = self.supabase.table('guests').select('id').limit(1).execute()
            return True
            
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            return False


# Create global database manager instance
db_manager = DatabaseManager()


def get_db() -> Client:
    """Dependency for getting Supabase database client"""
    return db_manager.get_client()


async def check_database_health() -> dict:
    """Check database health status"""
    try:
        if not db_manager.supabase:
            return {
                "status": "unhealthy",
                "error": "Database client not initialized"
            }
        
        # Test connection
        response = db_manager.supabase.table('guests').select('id').limit(1).execute()
        
        return {
            "status": "healthy",
            "type": "supabase",
            "connected": True
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "type": "supabase",
            "error": str(e)
        }