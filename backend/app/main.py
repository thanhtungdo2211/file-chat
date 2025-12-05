from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.routes import pdf_routes, chat_routes
from app.services.cache_service import cache_service
from app.services.vector_store import vector_store
from app.models import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown."""
    # Startup
    print("Starting up...")
    await cache_service.connect()
    print("Connected to Redis")
    
    yield
    
    # Shutdown
    print("Shutting down...")
    await cache_service.disconnect()
    print("Disconnected from Redis")


# Create FastAPI app
app = FastAPI(
    title="PDF Chat API",
    description="API for chatting with PDF documents using AI",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(pdf_routes.router)
app.include_router(chat_routes.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "PDF Chat API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    qdrant_ok = vector_store.check_connection()
    redis_ok = cache_service.check_connection()
    
    return HealthResponse(
        status="healthy" if (qdrant_ok and redis_ok) else "degraded",
        qdrant_connected=qdrant_ok,
        redis_connected=redis_ok
    )
