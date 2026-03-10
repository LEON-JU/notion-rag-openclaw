"""
FastAPI 服务模块
提供语义搜索 API
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from src.config import Config
from src.embedding import EmbeddingClient
from src.vector_store import VectorStore
from src.sync_service import SyncService

# 初始化 FastAPI 应用
app = FastAPI(
    title="Notion RAG API",
    description="基于 Notion 的语义搜索 API",
    version="1.0.0"
)

# 初始化服务
embedding_client = None
vector_store = None
sync_service = None


def init_services():
    """初始化服务"""
    global embedding_client, vector_store, sync_service

    if embedding_client is None:
        embedding_client = EmbeddingClient()
    if vector_store is None:
        vector_store = VectorStore()
    if sync_service is None:
        sync_service = SyncService()


# 请求模型
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filters: Optional[Dict[str, Any]] = None


class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]


# API 端点

@app.on_event("startup")
async def startup():
    """启动时初始化服务"""
    print("🚀 启动服务...")
    init_services()
    print("✅ 服务启动完成")


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "Notion RAG API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
async def health():
    """健康检查"""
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
    """获取系统状态"""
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
    语义搜索

    Args:
        request: 搜索请求

    Returns:
        搜索结果
    """
    init_services()

    if not request.query:
        raise HTTPException(status_code=400, detail="查询不能为空")

    try:
        # 向量化查询
        query_embedding = embedding_client.embed(request.query)

        # 搜索向量库
        results = vector_store.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            where=request.filters
        )

        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@app.post("/api/sync")
async def sync():
    """
    手动同步

    Returns:
        同步结果
    """
    init_services()

    try:
        stats = sync_service.sync_all()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"同步失败: {str(e)}")


@app.post("/api/clear")
async def clear():
    """清空向量库"""
    init_services()

    try:
        vector_store.clear()
        return {"status": "success", "message": "向量库已清空"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清空失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    print("=" * 50)
    print("🚀 启动 Notion RAG API 服务")
    print("=" * 50)
    Config.print_config()

    uvicorn.run(
        "main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
