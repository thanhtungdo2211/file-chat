from langchain_openai import ChatOpenAI
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from typing import List, Dict, Any, Optional
import uuid
from app.config import settings
from app.services.vector_store import vector_store
from app.services.cache_service import cache_service


class ChatService:
    """Service for handling chat interactions with RAG."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.openai_api_key,
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=0.7
        )
        
        self.qa_prompt = PromptTemplate(
            template="""You are a helpful AI assistant that answers questions based on the provided context from PDF documents.

Context from documents:
{context}

Question: {question}

Instructions:
- Answer the question based on the context provided
- If the context doesn't contain enough information, say so
- Be concise but thorough
- Cite specific parts of the documents when relevant

Answer:""",
            input_variables=["context", "question"]
        )
    
    async def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        document_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Process a chat message and generate response.
        
        Args:
            message: User message
            session_id: Optional session ID for history
            document_ids: Optional list of document IDs to search
            
        Returns:
            Dict with response, sources, and session_id
        """
        # Generate session ID if not provided
        if not session_id:
            session_id = str(uuid.uuid4())
        
        # Check cache first
        cache_key = f"chat:{session_id}:{hash(message)}"
        cached_response = await cache_service.get(cache_key)
        if cached_response:
            return cached_response
        
        # Retrieve relevant documents
        relevant_docs = await vector_store.similarity_search(
            query=message,
            k=4,
            document_ids=document_ids
        )
        
        if not relevant_docs:
            response_text = "I don't have any documents to reference. Please upload a PDF first."
            sources = []
        else:
            # Build context from retrieved documents
            context = "\n\n".join([
                f"[From {doc['metadata']['filename']}, chunk {doc['metadata']['chunk_index']}]:\n{doc['text']}"
                for doc in relevant_docs
            ])
            
            # Generate response using LLM
            prompt = self.qa_prompt.format(context=context, question=message)
            response = await self.llm.ainvoke(prompt)
            response_text = response.content
            
            # Format sources
            sources = [
                {
                    "filename": doc["metadata"]["filename"],
                    "chunk_index": doc["metadata"]["chunk_index"],
                    "score": doc["metadata"]["score"]
                }
                for doc in relevant_docs
            ]
        
        result = {
            "response": response_text,
            "sources": sources,
            "session_id": session_id
        }
        
        # Cache the response
        await cache_service.set(cache_key, result, expire=1800)  # 30 minutes
        
        # Add to chat history
        await cache_service.add_to_chat_history(
            session_id=session_id,
            message=message,
            response=response_text,
            sources=sources
        )
        
        return result
    
    async def get_chat_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get chat history for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of chat messages
        """
        return await cache_service.get_chat_history(session_id)
    
    async def clear_chat_history(self, session_id: str):
        """Clear chat history for a session.
        
        Args:
            session_id: Session identifier
        """
        await cache_service.clear_chat_history(session_id)


# Global chat service instance
chat_service = ChatService()
