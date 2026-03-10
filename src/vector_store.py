"""
ChromaDB Vector Store Module
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from pathlib import Path
from src.config import Config


class VectorStore:
    """Vector Store Client"""

    def __init__(self, path: Optional[str] = None, collection_name: Optional[str] = None):
        """
        Initialize the vector store

        Args:
            path: Path to the vector store (defaults to reading from configuration)
            collection_name: Collection name (defaults to reading from configuration)
        """
        self.path = path or Config.VECTOR_DB_PATH
        self.collection_name = collection_name or Config.COLLECTION_NAME

        # Create directory
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=self.path,
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )

    def add_documents(
        self,
        ids: List[str],
        texts: List[str],
        embeddings: Optional[List[List[float]]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        Add documents to the vector store

        Args:
            ids: List of document IDs
            texts: List of text content
            embeddings: List of embeddings (optional, if not provided will use built-in embedding)
            metadatas: List of metadata (optional)
        """
        try:
            self.collection.add(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas
            )
            print(f"✅ Added {len(ids)} documents to the vector store")
        except Exception as e:
            print(f"❌ Failed to add documents: {e}")
            raise

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Semantic search

        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            where: Optional filter conditions

        Returns:
            List of search results, each containing id, score, text, metadata
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where
            )

            # Format results
            formatted_results = []
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "score": 1 - results["distances"][0][i]  # Convert to similarity score
                })

            return formatted_results
        except Exception as e:
            print(f"❌ Search failed: {e}")
            raise

    def delete(self, ids: List[str]) -> None:
        """
        Delete documents

        Args:
            ids: List of document IDs
        """
        try:
            self.collection.delete(ids=ids)
            print(f"✅ Deleted {len(ids)} documents")
        except Exception as e:
            print(f"❌ Deletion failed: {e}")
            raise

    def clear(self) -> None:
        """Clear the entire collection"""
        try:
            # Delete and recreate the collection
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"✅ Cleared collection {self.collection_name}")
        except Exception as e:
            print(f"❌ Clear failed: {e}")
            raise

    def count(self) -> int:
        """Get document count"""
        return self.collection.count()

    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        return {
            "path": self.path,
            "collection_name": self.collection_name,
            "document_count": self.count()
        }


if __name__ == "__main__":
    # Test vector store
    print("🧪 Testing vector store...")

    store = VectorStore()

    # Clear test
    store.clear()

    # Add test documents
    ids = ["doc1", "doc2", "doc3"]
    texts = ["Python is a programming language", "Artificial intelligence is changing the world", "Machine learning is a subset of AI"]
    embeddings = [
        [0.1, 0.2, 0.3] * 341,  # 1024 dimensions
        [0.2, 0.3, 0.4] * 341,
        [0.3, 0.4, 0.5] * 341
    ]
    metadatas = [
        {"source": "test", "page_id": "page1"},
        {"source": "test", "page_id": "page2"},
        {"source": "test", "page_id": "page3"}
    ]

    store.add_documents(ids, texts, embeddings, metadatas)

    # Search test
    query = [0.15, 0.25, 0.35] * 341
    results = store.search(query, top_k=2)

    print(f"\n🔍 Search results:")
    for i, result in enumerate(results):
        print(f"  {i+1}. [{result['score']:.2f}] {result['text']}")

    # Statistics
    print(f"\n📊 Stats: {store.get_stats()}")