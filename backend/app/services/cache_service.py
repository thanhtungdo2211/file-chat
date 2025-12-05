import redis.asyncio as redis
from typing import Optional, Any
import json
import time
from app.config import settings


class CacheService:
    """Redis caching service for chat responses and metadata."""
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        self.redis_client = await redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            decode_responses=True
        )
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis_client:
            await self.redis_client.close()
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        if not self.redis_client:
            return None
        
        try:
            value = await self.redis_client.get(key)
            if value:
                return json.loads(value)
        except Exception as e:
            print(f"Cache get error: {e}")
        return None
    
    async def set(self, key: str, value: Any, expire: int = 3600):
        """Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            expire: Expiration time in seconds (default 1 hour)
        """
        if not self.redis_client:
            return
        
        try:
            await self.redis_client.setex(
                key,
                expire,
                json.dumps(value)
            )
        except Exception as e:
            print(f"Cache set error: {e}")
    
    async def delete(self, key: str):
        """Delete key from cache.
        
        Args:
            key: Cache key
        """
        if not self.redis_client:
            return
        
        try:
            await self.redis_client.delete(key)
        except Exception as e:
            print(f"Cache delete error: {e}")
    
    async def get_chat_history(self, session_id: str) -> list:
        """Get chat history for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of chat messages
        """
        history = await self.get(f"chat_history:{session_id}")
        return history or []
    
    async def add_to_chat_history(
        self,
        session_id: str,
        message: str,
        response: str,
        sources: list
    ):
        """Add message to chat history.
        
        Args:
            session_id: Session identifier
            message: User message
            response: AI response
            sources: Source documents
        """
        history = await self.get_chat_history(session_id)
        history.append({
            "message": message,
            "response": response,
            "sources": sources,
            "timestamp": str(int(time.time()))
        })
        
        # Keep last 50 messages
        if len(history) > 50:
            history = history[-50:]
        
        await self.set(f"chat_history:{session_id}", history, expire=86400)  # 24 hours
    
    async def clear_chat_history(self, session_id: str):
        """Clear chat history for a session.
        
        Args:
            session_id: Session identifier
        """
        await self.delete(f"chat_history:{session_id}")
    
    def check_connection(self) -> bool:
        """Check if Redis is accessible."""
        try:
            if self.redis_client:
                import asyncio
                asyncio.create_task(self.redis_client.ping())
                return True
        except Exception:
            pass
        return False


# Global cache service instance
cache_service = CacheService()
