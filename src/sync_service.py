"""
Synchronization Service Module
Sync content from Notion to the vector store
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
    """Synchronization Service"""

    def __init__(self):
        """Initialize synchronization service"""
        self.notion_client = NotionClient()
        self.chunker = TextChunker()
        self.embedding_client = EmbeddingClient()
        self.vector_store = VectorStore()

        # Synchronization state file
        self.state_file = Path(Config.VECTOR_DB_PATH).parent / "sync_state.json"
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        """Load synchronization state"""
        if self.state_file.exists():
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"pages": {}}

    def _save_state(self) -> None:
        """Save synchronization state"""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def _compute_hash(self, text: str) -> str:
        """Compute the hash of the text"""
        return hashlib.md5(text.encode()).hexdigest()

    def sync_page(self, page_id: str) -> int:
        """
        Sync a single page

        Args:
            page_id: Page ID

        Returns:
            Number of chunks synced
        """
        print(f"\n🔄 Starting to sync page: {page_id}")

        # Get page information
        try:
            page = self.notion_client.get_page(page_id)
        except Exception as e:
            print(f"❌ Failed to get page: {e}")
            return 0

        title = self.notion_client.get_page_title(page)
        print(f"📖 Page title: {title}")

        # Get page content
        content = self.notion_client.get_page_content(page_id)

        if not content.strip():
            print("⚠️ Page content is empty, skipping")
            return 0

        # Check if update is needed
        current_hash = self._compute_hash(content)
        last_hash = self.state["pages"].get(page_id, {}).get("hash")

        if last_hash == current_hash:
            print("✅ Page content has not changed, skipping")
            return 0

        print(f"📝 Page content: {len(content)} characters")

        # Chunking the content
        chunks = self.chunker.chunk(content, metadata={
            "page_id": page_id,
            "page_title": title,
            "page_url": self.notion_client.get_page_url(page_id)
        })

        print(f"✂️ Chunking completed: {len(chunks)} chunks")

        if not chunks:
            return 0

        # Generate IDs and texts
        ids = [f"{page_id}_{chunk['metadata']['chunk_index']}" for chunk in chunks]
        texts = [chunk["content"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]

        # Vectorize
        print("🧠 Starting vectorization...")
        embeddings = self.embedding_client.embed_batch_with_chunks(texts, batch_size=50)

        # Delete old documents (if any)
        existing_ids = [f"{page_id}_{i}" for i in range(100)]  # Estimated max chunk count
        try:
            self.vector_store.delete(existing_ids)
        except:
            pass

        # Add new documents
        self.vector_store.add_documents(ids, texts, embeddings, metadatas)

        # Update state
        self.state["pages"][page_id] = {
            "hash": current_hash,
            "title": title,
            "chunk_count": len(chunks)
        }
        self._save_state()

        print(f"✅ Sync completed: {len(chunks)} chunks")
        return len(chunks)

    def sync_all(self) -> Dict[str, int]:
        """
        Sync all pages

        Returns:
            Synchronization statistics
        """
        print("=" * 50)
        print("🚀 Starting to sync all pages")
        print("=" * 50)

        # Get all pages
        pages = self.notion_client.search_pages()

        if not pages:
            print("⚠️ No pages found")
            return {"total": 0, "synced": 0, "skipped": 0}

        print(f"📄 Found {len(pages)} pages")

        # Sync each page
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
        print("📊 Sync completed")
        print(f"  Total pages: {stats['total']}")
        print(f"  Synced: {stats['synced']}")
        print(f"  Skipped: {stats['skipped']}")
        print("=" * 50)

        return stats

    def get_status(self) -> Dict[str, Any]:
        """Get synchronization status"""
        return {
            "vector_db": self.vector_store.get_stats(),
            "sync_state": self.state
        }


if __name__ == "__main__":
    # Test synchronization service
    print("🧪 Testing synchronization service...")

    try:
        service = SyncService()

        # Sync all pages
        stats = service.sync_all()

        # Get status
        status = service.get_status()
        print(f"\n📊 Vector store status:")
        print(f"  Document count: {status['vector_db']['document_count']}")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()