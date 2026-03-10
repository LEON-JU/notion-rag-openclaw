"""
Text Chunking Module
Intelligent chunking, supports overlap
"""
import tiktoken
from typing import List, Tuple
from src.config import Config


class TextChunker:
    """Text Chunker"""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        Initialize the chunker

        Args:
            chunk_size: Size of each chunk (tokens, defaults to reading from configuration)
            chunk_overlap: Overlap size (tokens, defaults to reading from configuration)
        """
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
        self.encoding = tiktoken.get_encoding("cl100k_base")  # Using GPT-4 tokenizer

    def count_tokens(self, text: str) -> int:
        """
        Count the number of tokens

        Args:
            text: Input text

        Returns:
            Token count
        """
        return len(self.encoding.encode(text))

    def split_by_paragraphs(self, text: str) -> List[str]:
        """
        Split text by paragraphs

        Args:
            text: Input text

        Returns:
            List of paragraphs
        """
        # Split by newline
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
        return paragraphs

    def chunk(self, text: str, metadata: dict = None) -> List[dict]:
        """
        Intelligent chunking

        Args:
            text: Input text
            metadata: Metadata (will be copied to each chunk)

        Returns:
            List of chunks, each containing content, metadata, chunk_index
        """
        if not text:
            return []

        # Split by paragraphs
        paragraphs = self.split_by_paragraphs(text)

        chunks = []
        current_chunk = ""
        current_tokens = 0
        chunk_index = 0

        for paragraph in paragraphs:
            paragraph_tokens = self.count_tokens(paragraph)

            # If the current chunk is empty, directly add the paragraph
            if current_tokens == 0:
                current_chunk = paragraph
                current_tokens = paragraph_tokens
            # If adding the paragraph does not exceed the limit
            elif current_tokens + paragraph_tokens <= self.chunk_size:
                current_chunk += "\n\n" + paragraph
                current_tokens += paragraph_tokens
            # Otherwise, save the current chunk and start a new one
            else:
                # Add overlap if configured
                if self.chunk_overlap > 0 and len(chunks) > 0:
                    overlap_text = chunks[-1]["content"][-self.chunk_overlap:]
                    current_chunk = overlap_text + "\n\n" + paragraph
                    current_tokens = self.count_tokens(current_chunk)
                else:
                    current_chunk = paragraph
                    current_tokens = paragraph_tokens

                # Save the previous chunk
                if chunks:
                    chunks[-1]["content"] = chunks[-1]["content"][:-self.chunk_overlap]

                # Save the current chunk
                chunks.append({
                    "content": current_chunk,
                    "metadata": {**metadata, "chunk_index": chunk_index} if metadata else {"chunk_index": chunk_index}
                })
                chunk_index += 1

        # Save the last chunk
        if current_chunk and (not chunks or current_chunk != chunks[-1]["content"]):
            chunks.append({
                "content": current_chunk,
                "metadata": {**metadata, "chunk_index": chunk_index} if metadata else {"chunk_index": chunk_index}
            })

        # If there is only one paragraph and it's too long, split by tokens
        if len(chunks) == 1 and self.count_tokens(chunks[0]["content"]) > self.chunk_size:
            return self._split_long_text(text, metadata)

        return chunks

    def _split_long_text(self, text: str, metadata: dict = None) -> List[dict]:
        """
        Split very long text (by tokens)

        Args:
            text: Input text
            metadata: Metadata

        Returns:
            List of chunks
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
    # Test chunking
    print("🧪 Testing text chunking...")

    chunker = TextChunker(chunk_size=100, chunk_overlap=20)

    # Test text
    text = """
    Python is a high-level programming language created by Guido van Rossum in 1991.

    Its design philosophy emphasizes readability of code and a simple syntax. Compared to languages like C++ or Java, Python allows developers to express concepts with fewer lines of code.

    Python supports multiple programming paradigms, including object-oriented, imperative, functional, and procedural programming. It has a fully dynamic type system and automatic memory management.

    Python is widely used in fields like data science, machine learning, web development, and automation.
    """

    metadata = {
        "page_id": "test_page",
        "page_title": "Introduction to Python"
    }

    chunks = chunker.chunk(text, metadata)

    print(f"\n✅ Chunking completed, {len(chunks)} chunks:")
    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i + 1} ({chunker.count_tokens(chunk['content'])} tokens):")
        print(f"  {chunk['content'][:100]}...")
        print(f"  Metadata: {chunk['metadata']}")