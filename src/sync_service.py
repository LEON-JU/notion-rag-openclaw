"""
同步服务模块
从 Notion 同步内容到向量库
"""
from typing import List, Dict, Any
import hashlib
from pathlib import Path
import json
from src.notion_client import NotionClient
from src.text_chunker import TextChunker
from src.embedding import EmbeddingClient
from src.vector_store import VectorStore
from src.config import Config


class SyncService:
    """同步服务"""

    def __init__(self):
        """初始化同步服务"""
        self.notion_client = NotionClient()
        self.chunker = TextChunker()
        self.embedding_client = EmbeddingClient()
        self.vector_store = VectorStore()

        # 同步状态文件
        self.state_file = Path(Config.VECTOR_DB_PATH).parent / "sync_state.json"
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        """加载同步状态"""
        if self.state_file.exists():
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"pages": {}}

    def _save_state(self) -> None:
        """保存同步状态"""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def _compute_hash(self, text: str) -> str:
        """计算文本哈希"""
        return hashlib.md5(text.encode()).hexdigest()

    def sync_page(self, page_id: str) -> int:
        """
        同步单个页面

        Args:
            page_id: 页面 ID

        Returns:
            同步的块数量
        """
        print(f"\n🔄 开始同步页面: {page_id}")

        # 获取页面信息
        try:
            page = self.notion_client.get_page(page_id)
        except Exception as e:
            print(f"❌ 获取页面失败: {e}")
            return 0

        title = self.notion_client.get_page_title(page)
        print(f"📖 页面标题: {title}")

        # 获取页面内容
        content = self.notion_client.get_page_content(page_id)

        if not content.strip():
            print("⚠️ 页面内容为空，跳过")
            return 0

        # 检查是否需要更新
        current_hash = self._compute_hash(content)
        last_hash = self.state["pages"].get(page_id, {}).get("hash")

        if last_hash == current_hash:
            print("✅ 页面内容未变化，跳过")
            return 0

        print(f"📝 页面内容: {len(content)} 字符")

        # 分块
        chunks = self.chunker.chunk(content, metadata={
            "page_id": page_id,
            "page_title": title,
            "page_url": self.notion_client.get_page_url(page_id)
        })

        print(f"✂️ 分块完成: {len(chunks)} 个块")

        if not chunks:
            return 0

        # 生成 ID 和文本
        ids = [f"{page_id}_{chunk['metadata']['chunk_index']}" for chunk in chunks]
        texts = [chunk["content"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]

        # 向量化
        print("🧠 开始向量化...")
        embeddings = self.embedding_client.embed_batch_with_chunks(texts, batch_size=50)

        # 删除旧的文档（如果存在）
        existing_ids = [f"{page_id}_{i}" for i in range(100)]  # 估计最大块数
        try:
            self.vector_store.delete(existing_ids)
        except:
            pass

        # 添加新文档
        self.vector_store.add_documents(ids, texts, embeddings, metadatas)

        # 更新状态
        self.state["pages"][page_id] = {
            "hash": current_hash,
            "title": title,
            "chunk_count": len(chunks)
        }
        self._save_state()

        print(f"✅ 同步完成: {len(chunks)} 个块")
        return len(chunks)

    def sync_all(self) -> Dict[str, int]:
        """
        同步所有页面

        Returns:
            同步统计
        """
        print("=" * 50)
        print("🚀 开始同步所有页面")
        print("=" * 50)

        # 获取所有页面
        pages = self.notion_client.search_pages()

        if not pages:
            print("⚠️ 未找到任何页面")
            return {"total": 0, "synced": 0, "skipped": 0}

        print(f"📄 找到 {len(pages)} 个页面")

        # 同步每个页面
        stats = {
            "total": len(pages),
            "synced": 0,
            "skipped": 0
        }

        for i, page in enumerate(pages, 1):
            page_id = page["id"]
            print(f"\n[{i}/{len(pages)}] ", end="")

            chunk_count = self.sync_page(page_id)
            if chunk_count > 0:
                stats["synced"] += 1
            else:
                stats["skipped"] += 1

        print("\n" + "=" * 50)
        print("📊 同步完成")
        print(f"  总页面: {stats['total']}")
        print(f"  已同步: {stats['synced']}")
        print(f"  已跳过: {stats['skipped']}")
        print("=" * 50)

        return stats

    def get_status(self) -> Dict[str, Any]:
        """获取同步状态"""
        return {
            "vector_db": self.vector_store.get_stats(),
            "sync_state": self.state
        }


if __name__ == "__main__":
    # 测试同步服务
    print("🧪 测试同步服务...")

    try:
        service = SyncService()

        # 同步所有页面
        stats = service.sync_all()

        # 获取状态
        status = service.get_status()
        print(f"\n📊 向量库状态:")
        print(f"  文档数: {status['vector_db']['document_count']}")

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
