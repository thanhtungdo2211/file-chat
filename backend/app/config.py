from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Union
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    openai_api_key: str = ""  # Optional if using local embeddings
    
    # Embedding Configuration
    use_local_embeddings: bool = True  # Use free local embeddings by default
    
    # LLM Configuration
    llm_model: str = "gpt-3.5-turbo"
    embedding_model: str = "text-embedding-ada-002"  # Only used if use_local_embeddings=False
    
    # Qdrant Configuration
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "pdf_documents"
    
    # Redis Configuration
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Application Settings
    upload_dir: str = "./uploads"
    max_file_size: int = 10485760  # 10MB
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # CORS Settings
    allowed_origins: Union[List[str], str] = "http://localhost:3000,http://127.0.0.1:3000"
    
    @field_validator('allowed_origins', mode='before')
    @classmethod
    def parse_allowed_origins(cls, v):
        """Parse allowed_origins from comma-separated string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create upload directory if it doesn't exist
        os.makedirs(self.upload_dir, exist_ok=True)


# Global settings instance
settings = Settings()
