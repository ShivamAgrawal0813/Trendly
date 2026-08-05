"""
Policy Text Chunker.

Splits policy documents into overlapping chunks with metadata preservation.
"""

from typing import Any, Dict, List
from pydantic import BaseModel, Field


class PolicyChunk(BaseModel):
    """Represents a text chunk extracted from policy document."""

    text: str = Field(..., description="Chunk text content")
    chunk_id: int = Field(..., description="Zero-indexed chunk identifier")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata dictionary")


class PolicyChunker:
    """Recursively splits policy text into overlapping chunks."""

    def __init__(
        self,
        chunk_size: int = 600,
        chunk_overlap: int = 120,
        source_name: str = "trendly_policy.md",
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.source_name = source_name
        self.separators = ["\n\n", "\n", ". ", " ", ""]

    def split_text(self, text: str) -> List[PolicyChunk]:
        """
        Split raw text into PolicyChunk objects.
        """
        if not text or not text.strip():
            return []

        raw_chunks = self._recursive_split(text, self.separators)
        chunks: List[PolicyChunk] = []

        for chunk_text in raw_chunks:
            clean_text = chunk_text.strip()
            if clean_text:
                chunk_id = len(chunks)
                chunks.append(
                    PolicyChunk(
                        text=clean_text,
                        chunk_id=chunk_id,
                        metadata={
                            "source": self.source_name,
                            "chunk_id": chunk_id,
                            "char_count": len(clean_text),
                        },
                    )
                )

        return chunks

    def _recursive_split(self, text: str, separators: List[str]) -> List[str]:
        """Core recursive splitting helper."""
        if len(text) <= self.chunk_size:
            return [text]

        if not separators:
            # Fallback character slice
            chunks = []
            start = 0
            while start < len(text):
                end = start + self.chunk_size
                chunks.append(text[start:end])
                start = end - self.chunk_overlap
            return chunks

        sep = separators[0]
        sub_seps = separators[1:]
        splits = text.split(sep)

        final_chunks: List[str] = []
        current_chunk: List[str] = []
        current_length = 0

        for split in splits:
            item = split + (sep if sep != "" else "")
            if len(item) > self.chunk_size:
                # Sub-split oversized segments
                if current_chunk:
                    final_chunks.append("".join(current_chunk))
                    current_chunk = []
                    current_length = 0
                sub_splits = self._recursive_split(item, sub_seps)
                final_chunks.extend(sub_splits)
                continue

            if current_length + len(item) > self.chunk_size:
                merged = "".join(current_chunk)
                final_chunks.append(merged)
                # Apply overlap by taking trailing portion of previous chunk
                overlap_text = merged[-self.chunk_overlap :] if self.chunk_overlap > 0 else ""
                current_chunk = [overlap_text, item] if overlap_text else [item]
                current_length = sum(len(x) for x in current_chunk)
            else:
                current_chunk.append(item)
                current_length += len(item)

        if current_chunk:
            final_chunks.append("".join(current_chunk))

        return final_chunks
