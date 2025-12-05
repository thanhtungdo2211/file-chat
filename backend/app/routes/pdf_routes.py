from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os
import uuid
import aiofiles
from app.models import PDFUploadResponse, DocumentListResponse, DocumentInfo
from app.services.pdf_service import pdf_service
from app.config import settings
import json

router = APIRouter(prefix="/api/pdf", tags=["PDF Management"])

# In-memory document registry (in production, use a database)
documents_registry = {}
REGISTRY_FILE = os.path.join(settings.upload_dir, "documents_registry.json")


def load_registry():
    """Load documents registry from file."""
    global documents_registry
    if os.path.exists(REGISTRY_FILE):
        try:
            with open(REGISTRY_FILE, 'r') as f:
                documents_registry = json.load(f)
        except Exception as e:
            print(f"Error loading registry: {e}")
            documents_registry = {}


def save_registry():
    """Save documents registry to file."""
    try:
        with open(REGISTRY_FILE, 'w') as f:
            json.dump(documents_registry, f, indent=2)
    except Exception as e:
        print(f"Error saving registry: {e}")


# Load registry on startup
load_registry()


@router.post("/upload", response_model=PDFUploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process a PDF file.
    
    Args:
        file: PDF file to upload
        
    Returns:
        Upload response with document ID and metadata
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Check file size
    content = await file.read()
    if len(content) > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed size of {settings.max_file_size} bytes"
        )
    
    # Save file
    file_id = str(uuid.uuid4())
    file_path = os.path.join(settings.upload_dir, f"{file_id}.pdf")
    
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        # Process PDF
        document_id, num_chunks = await pdf_service.process_pdf(file_path, file.filename)
        
        # Register document
        documents_registry[document_id] = {
            "document_id": document_id,
            "filename": file.filename,
            "file_path": file_path,
            "upload_date": str(int(__import__('time').time())),
            "num_chunks": num_chunks,
            "file_size": len(content)
        }
        save_registry()
        
        return PDFUploadResponse(
            document_id=document_id,
            filename=file.filename,
            num_chunks=num_chunks,
            message="PDF uploaded and processed successfully"
        )
    
    except Exception as e:
        # Clean up file if processing failed
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@router.get("/list", response_model=DocumentListResponse)
async def list_documents():
    """List all uploaded documents.
    
    Returns:
        List of document metadata
    """
    documents = [
        DocumentInfo(**doc)
        for doc in documents_registry.values()
    ]
    
    return DocumentListResponse(
        documents=documents,
        total=len(documents)
    )


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document.
    
    Args:
        document_id: Document identifier
        
    Returns:
        Success message
    """
    if document_id not in documents_registry:
        raise HTTPException(status_code=404, detail="Document not found")
    
    doc_info = documents_registry[document_id]
    
    try:
        # Delete from vector store and filesystem
        await pdf_service.delete_document(document_id, doc_info.get("file_path"))
        
        # Remove from registry
        del documents_registry[document_id]
        save_registry()
        
        return {"message": "Document deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")
