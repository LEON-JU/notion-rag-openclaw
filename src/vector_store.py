"""
ChromaDB 向量库模块
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from pathlib import Path
from src.config import Config


class VectorStore:
    """向量存储客户端"""

    def __init__(self, path: Optional[str] = None, collection_name: Optional[str] = None):
        """
        初始化向量库

        Args:
            path: 向量库路径（默认从配置读取）
            collection_name: 集合名称（默认从配置读取）
        """
        self.path = path or Config.VECTOR_DB_PATH
        self.collection_name = collection_name or Config.COLLECTION_NAME

        # 创建目录
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)

        # 初始化 ChromaDB 客户端
        self.client = chromadb.PersistentClient(
            path=self.path,
            settings=Settings(anonymized_telemetry=False)
        )

        # 获取或创建集合
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}  # 使用余弦相似度
        )

    def add_documents(
        self,
        ids: List[str],
        texts: List[str],
        embeddings: Optional[List[List[float]]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        添加文档到向量库

        Args:
            ids: 文档 ID 列表
            texts: 文本内容列表
            embeddings: 向量列表（可选，如果不提供则使用内置嵌入）
            metadatas: 元数据列表（可选）
        """
        try:
            self.collection.add(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas
            )
            print(f"✅ 添加了 {len(ids)} 个文档到向量库")
        except Exception as e:
            print(f"❌ 添加文档失败: {e}")
            raise

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        语义搜索

        Args:
            query_embedding: 查询向量
            top_k: 返回结果数量
            where: 过滤条件（可选）

        Returns:
            搜索结果列表，每个结果包含 id, score, text, metadata
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where
            )

            # 格式化结果
            formatted_results = []
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "score": 1 - results["distances"][0][i]  # 转换为相似度分数
                })

            return formatted_results
        except Exception as e:
            print(f"❌ 搜索失败: {e}")
            raise

    def delete(self, ids: List[str]) -> None:
        """
        删除文档

        Args:
            ids: 文档 ID 列表
        """
        try:
            self.collection.delete(ids=ids)
            print(f"✅ 删除了 {len(ids)} 个文档")
        except Exception as e:
            print(f"❌ 删除失败: {e}")
            raise

    def clear(self) -> None:
        """清空整个集合"""
        try:
            # 删除并重新创建集合
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"✅ 已清空集合 {self.collection_name}")
        except Exception as e:
            print(f"❌ 清空失败: {e}")
            raise

    def count(self) -> int:
        """获取文档数量"""
        return self.collection.count()

    def get_stats(self) -> Dict[str, Any]:
        """获取向量库统计信息"""
        return {
            "path": self.path,
            "collection_name": self.collection_name,
            "document_count": self.count()
        }


if __name__ == "__main__":
    # 测试向量库
    print("🧪 测试向量库...")

    store = VectorStore()

    # 清空测试
    store.clear()

    # 添加测试文档
    ids = ["doc1", "doc2", "doc3"]
    texts = ["Python 是一门编程语言", "人工智能改变了世界", "机器学习是 AI 的子集"]
    embeddings = [
        [0.1, 0.2, 0.3] * 341,  # 1024 维
        [0.2, 0.3, 0.4] * 341,
        [0.3, 0.4, 0.5] * 341
    ]
    metadatas = [
        {"source": "test", "page_id": "page1"},
        {"source": "test", "page_id": "page2"},
        {"source": "test", "page_id": "page3"}
    ]

    store.add_documents(ids, texts, embeddings, metadatas)

    # 搜索测试
    query = [0.15, 0.25, 0.35] * 341
    results = store.search(query, top_k=2)

    print(f"\n🔍 搜索结果:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [{result['score']:.2f}] {result['text']}")

    # 统计信息
    print(f"\n📊 统计信息: {store.get_stats()}")
