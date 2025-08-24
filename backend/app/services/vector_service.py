"""
Vector database service using ChromaDB for knowledge base
"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import hashlib
import uuid
from loguru import logger

from app.core.config import settings


class VectorKnowledgeBase:
    """ChromaDB-based vector knowledge base for hotel information"""
    
    def __init__(self):
        try:
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=settings.CHROMA_DB_PATH,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
            
            # Initialize sentence transformer for embeddings
            self.encoder = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info(f"Vector knowledge base initialized with collection: {settings.CHROMA_COLLECTION_NAME}")
            
        except Exception as e:
            logger.error(f"Failed to initialize vector knowledge base: {str(e)}")
            raise
    
    def add_document(
        self,
        doc_id: str,
        content: str,
        metadata: Dict[str, Any],
        chunk_size: int = 1000,
        overlap: int = 200
    ) -> List[str]:
        """
        Add document to vector database with chunking
        
        Args:
            doc_id: Unique document identifier
            content: Document content
            metadata: Document metadata
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
        
        Returns:
            List of chunk IDs
        """
        try:
            # Split content into chunks
            chunks = self._split_text(content, chunk_size, overlap)
            
            chunk_ids = []
            embeddings = []
            chunk_texts = []
            chunk_metadata = []
            
            for i, chunk in enumerate(chunks):
                # Create unique chunk ID
                chunk_id = f"{doc_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                
                # Generate embedding
                embedding = self.encoder.encode(chunk).tolist()
                embeddings.append(embedding)
                chunk_texts.append(chunk)
                
                # Add chunk-specific metadata
                chunk_meta = metadata.copy()
                chunk_meta.update({
                    "doc_id": doc_id,
                    "chunk_index": i,
                    "chunk_id": chunk_id,
                    "total_chunks": len(chunks)
                })
                chunk_metadata.append(chunk_meta)
            
            # Add to ChromaDB
            self.collection.add(
                ids=chunk_ids,
                embeddings=embeddings,
                documents=chunk_texts,
                metadatas=chunk_metadata
            )
            
            logger.info(f"Added document {doc_id} with {len(chunks)} chunks to vector database")
            return chunk_ids
            
        except Exception as e:
            logger.error(f"Failed to add document {doc_id} to vector database: {str(e)}")
            raise
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Search for similar content in vector database
        
        Args:
            query: Search query
            n_results: Number of results to return
            filter_metadata: Optional metadata filters
        
        Returns:
            Search results with documents, metadata, and distances
        """
        try:
            # Generate query embedding
            query_embedding = self.encoder.encode(query).tolist()
            
            # Perform search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=filter_metadata
            )
            
            # Format results
            formatted_results = {
                "query": query,
                "results": []
            }
            
            if results['ids'][0]:  # Check if we have results
                for i in range(len(results['ids'][0])):
                    result = {
                        "id": results['ids'][0][i],
                        "document": results['documents'][0][i],
                        "metadata": results['metadatas'][0][i],
                        "distance": results['distances'][0][i] if 'distances' in results else None
                    }
                    formatted_results["results"].append(result)
            
            logger.info(f"Vector search for '{query}' returned {len(formatted_results['results'])} results")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Vector search failed for query '{query}': {str(e)}")
            return {"query": query, "results": []}
    
    def delete_document(self, doc_id: str) -> bool:
        """
        Delete document and all its chunks from vector database
        
        Args:
            doc_id: Document ID to delete
        
        Returns:
            True if deletion was successful
        """
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"doc_id": doc_id}
            )
            
            if results['ids']:
                # Delete all chunks
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted document {doc_id} and {len(results['ids'])} chunks from vector database")
                return True
            else:
                logger.warning(f"Document {doc_id} not found in vector database")
                return False
                
        except Exception as e:
            logger.error(f"Failed to delete document {doc_id} from vector database: {str(e)}")
            return False
    
    def update_document(
        self,
        doc_id: str,
        content: str,
        metadata: Dict[str, Any],
        chunk_size: int = 1000,
        overlap: int = 200
    ) -> List[str]:
        """
        Update document in vector database (delete old, add new)
        
        Args:
            doc_id: Document ID to update
            content: New document content
            metadata: New document metadata
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
        
        Returns:
            List of new chunk IDs
        """
        # Delete existing document
        self.delete_document(doc_id)
        
        # Add updated document
        return self.add_document(doc_id, content, metadata, chunk_size, overlap)
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector database collection"""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": settings.CHROMA_COLLECTION_NAME,
                "embedding_model": settings.EMBEDDING_MODEL
            }
        except Exception as e:
            logger.error(f"Failed to get collection stats: {str(e)}")
            return {"error": str(e)}
    
    def _split_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to split
            chunk_size: Maximum size of each chunk
            overlap: Number of characters to overlap between chunks
        
        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this isn't the last chunk, try to break at a sentence or word boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                last_sentence = text.rfind('.', start, end)
                if last_sentence > start + chunk_size - 100:
                    end = last_sentence + 1
                else:
                    # Look for word boundary
                    last_space = text.rfind(' ', start, end)
                    if last_space > start + chunk_size - 50:
                        end = last_space
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - overlap
            if start < 0:
                start = 0
        
        return chunks


# Global instance
vector_kb = VectorKnowledgeBase()