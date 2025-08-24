"""
Cache management utilities for ChromaDB cache service
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any

from .cache_service import cache_service

logger = logging.getLogger(__name__)


class CacheManager:
    """Utility class for managing cache operations"""
    
    @staticmethod
    async def get_cache_stats() -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            stats = {
                "collections": {},
                "total_entries": 0,
                "cache_info": {
                    "similarity_threshold": cache_service.similarity_threshold,
                    "expiry_hours": cache_service.expiry_hours,
                    "embedding_model": cache_service.embedding_model_name
                }
            }
            
            for collection_name, collection in cache_service._collections.items():
                try:
                    result = collection.get(include=["metadatas"])
                    entry_count = len(result["ids"])
                    
                    # Count expired entries
                    expired_count = 0
                    for metadata in result["metadatas"]:
                        if cache_service._is_expired(metadata["created_at"]):
                            expired_count += 1
                    
                    stats["collections"][collection_name] = {
                        "total_entries": entry_count,
                        "expired_entries": expired_count,
                        "active_entries": entry_count - expired_count
                    }
                    stats["total_entries"] += entry_count
                    
                except Exception as e:
                    logger.error(f"Failed to get stats for collection {collection_name}: {e}")
                    stats["collections"][collection_name] = {"error": str(e)}
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {"error": str(e)}
    
    @staticmethod
    async def cleanup_expired_entries() -> Dict[str, int]:
        """Clean up all expired entries and return counts"""
        try:
            cleared_count = cache_service.clear_expired_entries()
            return {
                "cleared_entries": cleared_count,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to cleanup expired entries: {e}")
            return {"error": str(e)}
    
    @staticmethod
    async def clear_all_cache() -> bool:
        """Clear all cache collections"""
        try:
            return cache_service.clear_cache()
        except Exception as e:
            logger.error(f"Failed to clear all cache: {e}")
            return False
    
    @staticmethod
    async def clear_agent_cache(agent_type: str, model_suite: str) -> bool:
        """Clear cache for specific agent type and model suite"""
        try:
            return cache_service.clear_cache(agent_type, model_suite)
        except Exception as e:
            logger.error(f"Failed to clear {agent_type}_{model_suite} cache: {e}")
            return False
    
    @staticmethod
    async def test_cache_performance(test_message: str = "This is a test message") -> Dict[str, Any]:
        """Test cache performance with a sample message"""
        try:
            from ..output_structures.sentiment_schema import SentimentOutput
            
            # Test cache miss (should be fast lookup)
            start_time = datetime.utcnow()
            result = await cache_service.lookup(
                message=test_message,
                agent_type="test",
                model_suite="light",
                output_class=SentimentOutput
            )
            miss_time = (datetime.utcnow() - start_time).total_seconds()
            
            # Test cache store
            test_output = SentimentOutput(
                sentiment_class="neutral",
                score=0.0,
                reason="Test cache entry"
            )
            
            start_time = datetime.utcnow()
            stored = await cache_service.store(
                message=test_message,
                output=test_output,
                agent_type="test",
                model_suite="light"
            )
            store_time = (datetime.utcnow() - start_time).total_seconds()
            
            # Test cache hit
            start_time = datetime.utcnow()
            cached_result = await cache_service.lookup(
                message=test_message,
                agent_type="test",
                model_suite="light",
                output_class=SentimentOutput
            )
            hit_time = (datetime.utcnow() - start_time).total_seconds()
            
            return {
                "cache_miss_time_seconds": miss_time,
                "cache_store_time_seconds": store_time,
                "cache_hit_time_seconds": hit_time,
                "store_successful": stored,
                "hit_successful": cached_result is not None,
                "test_message": test_message
            }
            
        except Exception as e:
            logger.error(f"Cache performance test failed: {e}")
            return {"error": str(e)}


# Global cache manager instance
cache_manager = CacheManager()