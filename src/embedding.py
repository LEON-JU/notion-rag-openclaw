"""
SiliconFlow Vectorization Module
Uses OpenAI SDK compatible interface
"""
from openai import OpenAI
from typing import List, Optional
import numpy as np
from src.config import Config


class EmbeddingClient:
    """Embedding client"""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        Initialize embedding client

        Args:
            api_key: API key (defaults to reading from configuration)
            base_url: API base URL (defaults to reading from configuration)
        """
        self.api_key = api_key or Config.SILICONFLOW_API_KEY
        self.base_url = base_url or Config.SILICONFLOW_API_URL
        self.model = Config.SILICONFLOW_MODEL

        if not self.api_key:
            raise ValueError("API Key is not set. Please set the SILICONFLOW_API_KEY environment variable.")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def embed(self, text: str) -> List[float]:
        """
        Embed a single text

        Args:
            text: Input text

        Returns:
            List of embeddings
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"❌ Embedding failed: {e}")
            raise

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a batch of texts

        Args:
            texts: List of input texts

        Returns:
            List of embeddings
        """
        try:
            # Clean texts
            cleaned_texts = []
            for text in texts:
                # Remove empty or whitespace-only texts
                if not text or not text.strip():
                    cleaned_texts.append(" ")
                else:
                    # Truncate long texts (most models limit to 8192 tokens)
                    if len(text) > 10000:
                        text = text[:10000]
                    cleaned_texts.append(text)
            
            response = self.client.embeddings.create(
                model=self.model,
                input=cleaned_texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"❌ Batch embedding failed: {e}")
            # If batch fails, try embedding one by one
            print("🔄 Trying individual embeddings...")
            return self._embed_batch_fallback(texts)

    def _embed_batch_fallback(self, texts: List[str]) -> List[List[float]]:
        """
        Fallback method when batch embedding fails: Embed texts one by one

        Args:
            texts: List of input texts

        Returns:
            List of embeddings
        """
        all_embeddings = []
        for i, text in enumerate(texts):
            try:
                if not text or not text.strip():
                    text = " "
                elif len(text) > 10000:
                    text = text[:10000]
                
                embedding = self.embed(text)
                all_embeddings.append(embedding)
            except Exception as e:
                print(f"❌ Embedding of text {i+1} failed: {e}")
                # Use zero vector as fallback
                all_embeddings.append([0.0] * 1024)
        
        return all_embeddings

    def embed_batch_with_chunks(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """
        Batch embedding (handles large number of texts)

        Args:
            texts: List of input texts
            batch_size: Size of each batch

        Returns:
            List of embeddings
        """
        all_embeddings = []
        total = len(texts)

        for i in range(0, total, batch_size):
            batch = texts[i:i + batch_size]
            print(f"🔄 Embedding progress: {i + len(batch)}/{total}")
            
            try:
                embeddings = self.embed_batch(batch)
                all_embeddings.extend(embeddings)
            except Exception as e:
                print(f"❌ Batch embedding failed: {e}")
                # Use fallback method
                embeddings = self._embed_batch_fallback(batch)
                all_embeddings.extend(embeddings)

        return all_embeddings


if __name__ == "__main__":
    # Test embedding
    print("🧪 Testing embedding...")

    client = EmbeddingClient()

    # Single text test
    text = "This is a test text"
    embedding = client.embed(text)
    print(f"✅ Single text embedding successful: Embedding dimension {len(embedding)}")

    # Batch test
    texts = ["This is the first text", "This is the second text", "This is the third text"]
    embeddings = client.embed_batch(texts)
    print(f"✅ Batch embedding successful: {len(embeddings)} embeddings, dimension {len(embeddings[0])}")