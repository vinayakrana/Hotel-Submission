"""
Knowledge base model - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class KnowledgeDocument(BaseModel):
    """Knowledge document model for Supabase knowledge_documents table"""
    
    id: str
    title: str
    content: str
    document_type: str
    category: str
    metadata: Optional[Dict[str, Any]] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        title: str,
        content: str,
        document_type: str,
        category: str,
        metadata: Optional[Dict[str, Any]] = None,
        is_active: bool = True
    ):
        """Create a new knowledge document instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'title': title,
            'content': content,
            'document_type': document_type,
            'category': category,
            'metadata': metadata,
            'is_active': is_active,
            'created_at': datetime.utcnow().isoformat()
        }