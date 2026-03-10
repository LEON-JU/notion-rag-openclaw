"""
文本分块模块
智能分块，支持重叠
"""
import tiktoken
from typing import List, Tuple
from src.config import Config


class TextChunker:
    """文本分块器"""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        初始化分块器

        Args:
            chunk_size: 每块大小（tokens，默认从配置读取）
            chunk_overlap: 重叠大小（tokens，默认从配置读取）
        """
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
        self.encoding = tiktoken.get_encoding("cl100k_base")  # 使用 GPT-4 的分词器

    def count_tokens(self, text: str) -> int:
        """
        计算 token 数量

        Args:
            text: 输入文本

        Returns:
            token 数量
        """
        return len(self.encoding.encode(text))

    def split_by_paragraphs(self, text: str) -> List[str]:
        """
        按段落分割文本

        Args:
            text: 输入文本

        Returns:
            段落列表
        """
        # 按换行符分割
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
        return paragraphs

    def chunk(self, text: str, metadata: dict = None) -> List[dict]:
        """
        智能分块

        Args:
            text: 输入文本
            metadata: 元数据（会复制到每个块）

        Returns:
            块列表，每个块包含 content, metadata, chunk_index
        """
        if not text:
            return []

        # 按段落分割
        paragraphs = self.split_by_paragraphs(text)

        chunks = []
        current_chunk = ""
        current_tokens = 0
        chunk_index = 0

        for paragraph in paragraphs:
            paragraph_tokens = self.count_tokens(paragraph)

            # 如果当前块为空，直接添加
            if current_tokens == 0:
                current_chunk = paragraph
                current_tokens = paragraph_tokens
            # 如果添加后不超过限制
            elif current_tokens + paragraph_tokens <= self.chunk_size:
                current_chunk += "\n\n" + paragraph
                current_tokens += paragraph_tokens
            # 否则，保存当前块并开始新块
            else:
                # 添加重叠部分（如果配置了重叠）
                if self.chunk_overlap > 0 and len(chunks) > 0:
                    overlap_text = chunks[-1]["content"][-self.chunk_overlap:]
                    current_chunk = overlap_text + "\n\n" + paragraph
                    current_tokens = self.count_tokens(current_chunk)
                else:
                    current_chunk = paragraph
                    current_tokens = paragraph_tokens

                # 保存之前的块
                if chunks:
                    chunks[-1]["content"] = chunks[-1]["content"][:-self.chunk_overlap]

                # 保存当前块
                chunks.append({
                    "content": current_chunk,
                    "metadata": {**metadata, "chunk_index": chunk_index} if metadata else {"chunk_index": chunk_index}
                })
                chunk_index += 1

        # 保存最后一个块
        if current_chunk and (not chunks or current_chunk != chunks[-1]["content"]):
            chunks.append({
                "content": current_chunk,
                "metadata": {**metadata, "chunk_index": chunk_index} if metadata else {"chunk_index": chunk_index}
            })

        # 如果只有一段且太长，按 token 分割
        if len(chunks) == 1 and self.count_tokens(chunks[0]["content"]) > self.chunk_size:
            return self._split_long_text(text, metadata)

        return chunks

    def _split_long_text(self, text: str, metadata: dict = None) -> List[dict]:
        """
        分割超长文本（按 token）

        Args:
            text: 输入文本
            metadata: 元数据

        Returns:
            块列表
        """
        tokens = self.encoding.encode(text)
        chunks = []
        chunk_index = 0

        for i in range(0, len(tokens), self.chunk_size):
            chunk_tokens = tokens[i:i + self.chunk_size]
            chunk_text = self.encoding.decode(chunk_tokens)

            chunks.append({
                "content": chunk_text,
                "metadata": {**metadata, "chunk_index": chunk_index} if metadata else {"chunk_index": chunk_index}
            })
            chunk_index += 1

        return chunks


if __name__ == "__main__":
    # 测试分块
    print("🧪 测试文本分块...")

    chunker = TextChunker(chunk_size=100, chunk_overlap=20)

    # 测试文本
    text = """
    Python 是一门高级编程语言，由 Guido van Rossum 于 1991 年创建。

    它的设计哲学强调代码的可读性和简洁的语法。与 C++ 或 Java 等语言相比，Python 让开发者能够用更少的代码行表达概念。

    Python 支持多种编程范式，包括面向对象、命令式、函数式和过程式编程。它拥有一个完全动态的类型系统和自动内存管理功能。

    Python 在数据科学、机器学习、Web 开发、自动化等领域广泛应用。
    """

    metadata = {
        "page_id": "test_page",
        "page_title": "Python 介绍"
    }

    chunks = chunker.chunk(text, metadata)

    print(f"\n✅ 分块完成，共 {len(chunks)} 个块:")
    for i, chunk in enumerate(chunks):
        print(f"\n块 {i + 1} ({chunker.count_tokens(chunk['content'])} tokens):")
        print(f"  {chunk['content'][:100]}...")
        print(f"  元数据: {chunk['metadata']}")
