"""
Unit tests for PolicyChunker.
"""

from app.rag.chunker import PolicyChunker


def test_policy_chunker_basic_split():
    """Test splitting sample text into overlapping chunks."""
    text = (
        "## 1. Shipping\n\n"
        "1.1 Dispatch times. Orders placed before 2:00 PM IST on a business day are dispatched the same day. "
        "Orders placed after 2:00 PM IST, on weekends, or on public holidays are dispatched the next business day.\n\n"
        "1.2 Delivery estimates. Metro cities: 2-4 business days. Non-metro cities: 4-7 business days."
    )

    chunker = PolicyChunker(chunk_size=150, chunk_overlap=30)
    chunks = chunker.split_text(text)

    assert len(chunks) > 0
    for idx, chunk in enumerate(chunks):
        assert chunk.chunk_id == idx
        assert chunk.metadata["source"] == "trendly_policy.md"
        assert chunk.metadata["chunk_id"] == idx
        assert len(chunk.text) > 0


def test_policy_chunker_empty_input():
    """Test chunker handles empty text input gracefully."""
    chunker = PolicyChunker()
    chunks = chunker.split_text("")
    assert chunks == []
