"""
FastAPI Service Module
Provides semantic search API
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from src.config import Config
from src.embedding import EmbeddingClient
from src.vector_store import VectorStore
from src.sync_service import SyncService

# Initialize FastAPI application
app = FastAPI(
    title="Notion RAG API",
    description="Semantic search API based on Notion",
    version="1.0.0"
)

# Initialize services
embedding_client = None
vector_store = None
sync_service = None


def init_services():
    """Initialize services"""
    global embedding_client, vector_store, sync_service

    if embedding_client is None:
        embedding_client = EmbeddingClient()
    if vector_store is None:
        vector_store = VectorStore()
    if sync_service is None:
        sync_service = SyncService()


# Request models
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filters: Optional[Dict[str, Any]] = None


class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]


# API Endpoints

@app.on_event("startup")
async def startup():
    """Initialize services on startup"""
    print("🚀 Starting services...")
    init_services()
    print("✅ Services started successfully")


@app.get("/")
async def root():
    """Root path"""
    return {
        "name": "Notion RAG API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "services": {
            "embedding": embedding_client is not None,
            "vector_store": vector_store is not None,
            "sync_service": sync_service is not None
        }
    }


@app.get("/api/status")
async def status():
    """Get system status"""
    init_services()

    vector_db_stats = vector_store.get_stats()
    sync_state = sync_service.get_status()["sync_state"]

    return {
        "vector_db": vector_db_stats,
        "sync": {
            "total_pages": len(sync_state.get("pages", {})),
            "pages": sync_state.get("pages", {})
        }
    }


@app.post("/api/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Semantic search

    Args:
        request: Search request

    Returns:
        Search results
    """
    init_services()

    if not request.query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        # Vectorize the query
        query_embedding = embedding_client.embed(request.query)

        # Search the vector store
        results = vector_store.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            where=request.filters
        )

        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.post("/api/sync")
async def sync():
    """
    Manual synchronization

    Returns:
        Synchronization results
    """
    init_services()

    try:
        stats = sync_service.sync_all()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Synchronization failed: {str(e)}")


@app.post("/api/clear")
async def clear():
    """Clear the vector store"""
    init_services()

    try:
        vector_store.clear()
        return {"status": "success", "message": "Vector store cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Clear failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    print("=" * 50)
    print("🚀 Starting Notion RAG API service")
    print("=" * 50)
    Config.print_config()

    uvicorn.run(
        "main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )