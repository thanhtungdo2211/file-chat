from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Dict, Any
import uuid
from app.config import settings


class VectorStore:
    """Qdrant vector store wrapper for document embeddings."""
    
    def __init__(self):
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port
        )
        self.collection_name = settings.qdrant_collection_name
        
        # Choose embedding model based on configuration
        if settings.use_local_embeddings:
            # Use free local HuggingFace embeddings
            from langchain_community.embeddings import HuggingFaceEmbeddings
            self.embeddings = HuggingFaceEmbeddings(
                model_name="all-MiniLM-L6-v2",  # Free, fast, 384-dim embeddings
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            self.vector_size = 384
        else:
            # Use OpenAI embeddings via OpenRouter
            from langchain_openai import OpenAIEmbeddings
            self.embeddings = OpenAIEmbeddings(
                model=settings.embedding_model,
                openai_api_key=settings.openai_api_key,
                openai_api_base="https://openrouter.ai/api/v1"
            )
            self.vector_size = 1536
        
        self._ensure_collection()
    
    def _ensure_collection(self):
        """Create collection if it doesn't exist."""
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]
        
        if self.collection_name not in collection_names:
            # Create collection with appropriate vector size
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE)
            )
    
    async def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict[str, Any]],
        document_id: str
    ) -> int:
        """Add document chunks to the vector store.
        
        Args:
            texts: List of text chunks
            metadatas: List of metadata dicts for each chunk
            document_id: Unique document identifier
            
        Returns:
            Number of chunks added
        """
        # Generate embeddings
        embeddings = self.embeddings.embed_documents(texts)
        
        # Create points for Qdrant
        points = []
        for idx, (text, embedding, metadata) in enumerate(zip(texts, embeddings, metadatas)):
            point_id = str(uuid.uuid4())
            payload = {
                "text": text,
                "document_id": document_id,
                "chunk_index": idx,
                **metadata
            }
            points.append(
                PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=payload
                )
            )
        
        # Upload to Qdrant
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        
        return len(points)
    
    async def similarity_search(
        self,
        query: str,
        k: int = 4,
        document_ids: List[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar documents.
        
        Args:
            query: Search query
            k: Number of results to return
            document_ids: Optional list of document IDs to filter by
            
        Returns:
            List of matching documents with text and metadata
        """
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Build filter if document_ids provided
        query_filter = None
        if document_ids:
            from qdrant_client.models import Filter, FieldCondition, MatchAny
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchAny(any=document_ids)
                    )
                ]
            )
        
        # Search
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=k,
            query_filter=query_filter
        )
        
        # Format results
        documents = []
        for result in results:
            documents.append({
                "text": result.payload.get("text", ""),
                "metadata": {
                    "document_id": result.payload.get("document_id"),
                    "chunk_index": result.payload.get("chunk_index"),
                    "filename": result.payload.get("filename", ""),
                    "score": result.score
                }
            })
        
        return documents
    
    async def delete_document(self, document_id: str) -> bool:
        """Delete all chunks for a document.
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if successful
        """
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=document_id)
                    )
                ]
            )
        )
        return True
    
    def check_connection(self) -> bool:
        """Check if Qdrant is accessible."""
        try:
            self.client.get_collections()
            return True
        except Exception:
            return False


# Global vector store instance
vector_store = VectorStore()
