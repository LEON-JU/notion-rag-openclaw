"""
硅基流动向量化模块
使用 OpenAI SDK 兼容接口
"""
from openai import OpenAI
from typing import List, Optional
import numpy as np
from src.config import Config


class EmbeddingClient:
    """向量化客户端"""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化向量化客户端

        Args:
            api_key: API 密钥（默认从配置读取）
            base_url: API 基础 URL（默认从配置读取）
        """
        self.api_key = api_key or Config.SILICONFLOW_API_KEY
        self.base_url = base_url or Config.SILICONFLOW_API_URL
        self.model = Config.SILICONFLOW_MODEL

        if not self.api_key:
            raise ValueError("API Key 未设置，请设置 SILICONFLOW_API_KEY 环境变量")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def embed(self, text: str) -> List[float]:
        """
        向量化单个文本

        Args:
            text: 输入文本

        Returns:
            向量列表
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"❌ 向量化失败: {e}")
            raise

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        批量向量化文本

        Args:
            texts: 输入文本列表

        Returns:
            向量列表
        """
        try:
            # 清理文本
            cleaned_texts = []
            for text in texts:
                # 移除空字符串或仅包含空白字符的文本
                if not text or not text.strip():
                    cleaned_texts.append(" ")
                else:
                    # 截断过长的文本（大多数模型限制为8192 tokens）
                    if len(text) > 10000:
                        text = text[:10000]
                    cleaned_texts.append(text)
            
            response = self.client.embeddings.create(
                model=self.model,
                input=cleaned_texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"❌ 批量向量化失败: {e}")
            # 如果批量失败，尝试逐个向量化
            print("🔄 尝试逐个向量化...")
            return self._embed_batch_fallback(texts)

    def _embed_batch_fallback(self, texts: List[str]) -> List[List[float]]:
        """
        批量向量化失败时的回退方案：逐个向量化

        Args:
            texts: 输入文本列表

        Returns:
            向量列表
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
                print(f"❌ 第 {i+1} 个文本向量化失败: {e}")
                # 使用零向量作为回退
                all_embeddings.append([0.0] * 1024)
        
        return all_embeddings

    def embed_batch_with_chunks(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """
        分批向量化（处理大量文本）

        Args:
            texts: 输入文本列表
            batch_size: 每批大小

        Returns:
            向量列表
        """
        all_embeddings = []
        total = len(texts)

        for i in range(0, total, batch_size):
            batch = texts[i:i + batch_size]
            print(f"🔄 向量化进度: {i + len(batch)}/{total}")
            
            try:
                embeddings = self.embed_batch(batch)
                all_embeddings.extend(embeddings)
            except Exception as e:
                print(f"❌ 批次向量化失败: {e}")
                # 使用回退方案
                embeddings = self._embed_batch_fallback(batch)
                all_embeddings.extend(embeddings)

        return all_embeddings


if __name__ == "__main__":
    # 测试向量化
    print("🧪 测试向量化...")

    client = EmbeddingClient()

    # 单文本测试
    text = "这是一个测试文本"
    embedding = client.embed(text)
    print(f"✅ 单文本向量化成功: 向量维度 {len(embedding)}")

    # 批量测试
    texts = ["这是第一个文本", "这是第二个文本", "这是第三个文本"]
    embeddings = client.embed_batch(texts)
    print(f"✅ 批量向量化成功: {len(embeddings)} 个向量，维度 {len(embeddings[0])}")
