from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict, Any, Tuple
import uuid
import os
from datetime import datetime
from app.config import settings
from app.services.vector_store import vector_store


class PDFService:
    """Service for PDF processing and document management."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
        )
    
    async def process_pdf(
        self,
        file_path: str,
        filename: str
    ) -> Tuple[str, int]:
        """Process a PDF file and store in vector database.
        
        Args:
            file_path: Path to PDF file
            filename: Original filename
            
        Returns:
            Tuple of (document_id, num_chunks)
        """
        # Extract text from PDF
        text = self._extract_text(file_path)
        
        if not text.strip():
            raise ValueError("No text could be extracted from the PDF")
        
        # Split into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        # Prepare metadata for each chunk
        metadatas = [
            {
                "filename": filename,
                "upload_date": datetime.now().isoformat(),
                "total_chunks": len(chunks)
            }
            for _ in chunks
        ]
        
        # Store in vector database
        num_chunks = await vector_store.add_documents(
            texts=chunks,
            metadatas=metadatas,
            document_id=document_id
        )
        
        return document_id, num_chunks
    
    def _extract_text(self, file_path: str) -> str:
        """Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        try:
            reader = PdfReader(file_path)
            text = ""
            
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            
            return text
        except Exception as e:
            raise ValueError(f"Error extracting text from PDF: {str(e)}")
    
    async def delete_document(self, document_id: str, file_path: str = None):
        """Delete a document from vector store and filesystem.
        
        Args:
            document_id: Document identifier
            file_path: Optional path to file to delete
        """
        # Delete from vector store
        await vector_store.delete_document(document_id)
        
        # Delete file if path provided
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Error deleting file: {e}")
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes.
        
        Args:
            file_path: Path to file
            
        Returns:
            File size in bytes
        """
        return os.path.getsize(file_path)


# Global PDF service instance
pdf_service = PDFService()
