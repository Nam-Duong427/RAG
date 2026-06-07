from fastapi import APIRouter
from app.core.redis_client import redis_client
from app.core.vector_store import vector_store

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint to verify service status."""

    redis_status = "connected" if redis_client.connected else "disconnected"

    try:
        vector_store.collection.count()
        chroma_status = "connected"
    except Exception:
        chroma_status = "disconnected"

    return {
        "status": "healthy",
        "services": {
            "redis": redis_status,
            "chroma": chroma_status
        }
    }
