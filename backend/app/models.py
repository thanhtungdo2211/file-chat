from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ChatMessage(BaseModel):
    """Chat message request model."""
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    document_ids: Optional[List[str]] = None  # Specific documents to search


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    sources: List[dict] = []  # Source documents used
    session_id: str


class PDFUploadResponse(BaseModel):
    """Response after PDF upload."""
    document_id: str
    filename: str
    num_chunks: int
    message: str


class DocumentInfo(BaseModel):
    """Document metadata."""
    document_id: str
    filename: str
    upload_date: str
    num_chunks: int
    file_size: int


class DocumentListResponse(BaseModel):
    """List of documents response."""
    documents: List[DocumentInfo]
    total: int


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    qdrant_connected: bool
    redis_connected: bool
