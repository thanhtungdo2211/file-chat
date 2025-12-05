from fastapi import APIRouter, HTTPException
from typing import List
from app.models import ChatMessage, ChatResponse
from app.services.chat_service import chat_service

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Send a chat message and get AI response.
    
    Args:
        message: Chat message with query and optional filters
        
    Returns:
        AI response with sources
    """
    try:
        result = await chat_service.chat(
            message=message.message,
            session_id=message.session_id,
            document_ids=message.document_ids
        )
        
        return ChatResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        List of chat messages
    """
    try:
        history = await chat_service.get_chat_history(session_id)
        return {"history": history, "session_id": session_id}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Success message
    """
    try:
        await chat_service.clear_chat_history(session_id)
        return {"message": "Chat history cleared successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing history: {str(e)}")
