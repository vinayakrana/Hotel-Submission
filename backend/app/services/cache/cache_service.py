"""
ChromaDB Cache Service for AI Agent Responses
Provides vector similarity-based caching with 48hr expiry
"""

import hashlib
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Type, Union
from dataclasses import asdict

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from pydantic import BaseModel

from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheService:
    """
    ChromaDB-based cache service for AI agent responses
    Uses sentence transformers for vector similarity matching
    """
    
    def __init__(self):
        self._client: Optional[chromadb.Client] = None
        self._embedding_model: Optional[SentenceTransformer] = None
        self._collections: Dict[str, chromadb.Collection] = {}
        
        # Cache configuration
        self.similarity_threshold = 0.85
        self.expiry_hours = 48
        self.embedding_model_name = "all-MiniLM-L6-v2"
        
        logger.info("Cache service initialized")
    
    @property
    def client(self) -> chromadb.Client:
        """Lazy initialization of ChromaDB client"""
        if self._client is None:
            try:
                # Use local file storage for persistence
                self._client = chromadb.PersistentClient(
                    path="./cache_data/chromadb",
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True
                    )
                )
                logger.info("ChromaDB client initialized with local storage")
            except Exception as e:
                logger.error(f"Failed to initialize ChromaDB client: {e}")
                # Fallback to in-memory client
                self._client = chromadb.Client()
                logger.warning("Using in-memory ChromaDB client as fallback")
        
        return self._client
    
    @property
    def embedding_model(self) -> SentenceTransformer:
        """Lazy initialization of sentence transformer model"""
        if self._embedding_model is None:
            try:
                self._embedding_model = SentenceTransformer(self.embedding_model_name)
                logger.info(f"Sentence transformer model loaded: {self.embedding_model_name}")
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                raise RuntimeError(f"Cannot initialize embedding model: {e}")
        
        return self._embedding_model
    
    def _get_collection_name(self, agent_type: str, model_suite: str) -> str:
        """Generate collection name using Option B format"""
        return f"{agent_type}_{model_suite}_cache"
    
    def _get_collection(self, agent_type: str, model_suite: str) -> chromadb.Collection:
        """Get or create collection for agent type and model suite"""
        collection_name = self._get_collection_name(agent_type, model_suite)
        
        if collection_name not in self._collections:
            try:
                # Try to get existing collection
                collection = self.client.get_collection(collection_name)
                logger.info(f"Retrieved existing collection: {collection_name}")
            except Exception:
                # Create new collection if doesn't exist
                collection = self.client.create_collection(
                    name=collection_name,
                    metadata={"agent_type": agent_type, "model_suite": model_suite}
                )
                logger.info(f"Created new collection: {collection_name}")
            
            self._collections[collection_name] = collection
        
        return self._collections[collection_name]
    
    def _create_message_hash(self, message: str) -> str:
        """Create deterministic hash for message"""
        return hashlib.sha256(message.encode('utf-8')).hexdigest()
    
    def _create_embedding(self, message: str) -> list:
        """Create embedding vector for message"""
        try:
            embedding = self.embedding_model.encode(message)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Failed to create embedding: {e}")
            raise
    
    def _is_expired(self, created_at_str: str) -> bool:
        """Check if cache entry is expired (48hrs)"""
        try:
            created_at = datetime.fromisoformat(created_at_str)
            expiry_time = created_at + timedelta(hours=self.expiry_hours)
            return datetime.utcnow() > expiry_time
        except Exception as e:
            logger.warning(f"Failed to parse timestamp {created_at_str}: {e}")
            return True  # Treat as expired if can't parse
    
    def _serialize_output(self, output: Union[BaseModel, dict]) -> dict:
        """Serialize output to dictionary"""
        if isinstance(output, BaseModel):
            return output.dict()
        elif hasattr(output, '__dict__'):
            return asdict(output)
        else:
            return dict(output)
    
    def _deserialize_output(self, output_data: dict, output_class: Type[BaseModel]) -> BaseModel:
        """Deserialize dictionary back to Pydantic model"""
        try:
            return output_class(**output_data)
        except Exception as e:
            logger.error(f"Failed to deserialize output: {e}")
            raise
    
    async def lookup(
        self, 
        message: str, 
        agent_type: str, 
        model_suite: str, 
        output_class: Type[BaseModel]
    ) -> Optional[BaseModel]:
        """
        Lookup cached response for similar message
        
        Args:
            message: User input message
            agent_type: Type of agent (sentiment, wellness, etc.)
            model_suite: Model suite (light, heavy, thinking)
            output_class: Pydantic model class for output
            
        Returns:
            Cached output if found and not expired, None otherwise
        """
        try:
            collection = self._get_collection(agent_type, model_suite)
            
            # Create embedding for lookup
            query_embedding = self._create_embedding(message)
            
            # Search for similar entries
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=1,
                include=["documents", "metadatas", "distances"]
            )
            
            if not results["ids"][0]:  # No results found
                logger.debug(f"Cache miss: No similar entries found for {agent_type}_{model_suite}")
                return None
            
            # Check similarity threshold
            distance = results["distances"][0][0]
            similarity = 1.0 - distance  # Convert distance to similarity
            
            if similarity < self.similarity_threshold:
                logger.debug(f"Cache miss: Similarity {similarity:.3f} below threshold {self.similarity_threshold}")
                return None
            
            # Get the cached entry
            cached_output = json.loads(results["documents"][0][0])
            metadata = results["metadatas"][0][0]
            
            # Check if expired
            if self._is_expired(metadata["created_at"]):
                logger.debug("Cache miss: Entry expired")
                # Could delete expired entry here, but let's keep it simple for now
                return None
            
            # Deserialize and return cached output
            result = self._deserialize_output(cached_output, output_class)
            logger.info(f"Cache hit: Similarity {similarity:.3f} for {agent_type}_{model_suite}")
            return result
            
        except Exception as e:
            logger.error(f"Cache lookup failed: {e}")
            return None  # Graceful degradation
    
    async def store(
        self, 
        message: str, 
        output: Union[BaseModel, dict], 
        agent_type: str, 
        model_suite: str
    ) -> bool:
        """
        Store agent response in cache
        
        Args:
            message: User input message
            output: Agent output to cache
            agent_type: Type of agent
            model_suite: Model suite used
            
        Returns:
            True if stored successfully, False otherwise
        """
        try:
            collection = self._get_collection(agent_type, model_suite)
            
            # Create entry components
            message_hash = self._create_message_hash(message)
            embedding = self._create_embedding(message)
            serialized_output = self._serialize_output(output)
            
            now = datetime.utcnow()
            metadata = {
                "agent_type": agent_type,
                "suite": model_suite,
                "created_at": now.isoformat(),
                "expires_at": (now + timedelta(hours=self.expiry_hours)).isoformat(),
                "message": message  # Store original message for debugging
            }
            
            # Store in ChromaDB
            collection.add(
                ids=[message_hash],
                embeddings=[embedding],
                documents=[json.dumps(serialized_output)],
                metadatas=[metadata]
            )
            
            logger.info(f"Cache stored: {agent_type}_{model_suite} entry for message hash {message_hash[:8]}...")
            return True
            
        except Exception as e:
            logger.error(f"Cache store failed: {e}")
            return False  # Graceful degradation
    
    def clear_expired_entries(self) -> int:
        """
        Clear all expired cache entries
        
        Returns:
            Number of entries cleared
        """
        cleared_count = 0
        try:
            for collection_name, collection in self._collections.items():
                # Get all entries
                all_entries = collection.get(include=["metadatas"])
                
                expired_ids = []
                for i, metadata in enumerate(all_entries["metadatas"]):
                    if self._is_expired(metadata["created_at"]):
                        expired_ids.append(all_entries["ids"][i])
                
                # Delete expired entries
                if expired_ids:
                    collection.delete(ids=expired_ids)
                    cleared_count += len(expired_ids)
                    logger.info(f"Cleared {len(expired_ids)} expired entries from {collection_name}")
            
        except Exception as e:
            logger.error(f"Failed to clear expired entries: {e}")
        
        return cleared_count
    
    def clear_cache(self, agent_type: str = None, model_suite: str = None) -> bool:
        """
        Clear cache for specific agent type/suite or all caches
        
        Args:
            agent_type: Specific agent type to clear (optional)
            model_suite: Specific model suite to clear (optional)
            
        Returns:
            True if cleared successfully
        """
        try:
            if agent_type and model_suite:
                # Clear specific collection
                collection_name = self._get_collection_name(agent_type, model_suite)
                if collection_name in self._collections:
                    self.client.delete_collection(collection_name)
                    del self._collections[collection_name]
                    logger.info(f"Cleared cache for {agent_type}_{model_suite}")
            else:
                # Clear all collections
                for collection_name in list(self._collections.keys()):
                    self.client.delete_collection(collection_name)
                self._collections.clear()
                logger.info("Cleared all caches")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")
            return False


# Global cache service instance
cache_service = CacheService()