"""
Unit tests for PolicyLoader.
"""

import pytest
from app.core.exceptions import ConfigurationException
from app.rag.loader import PolicyLoader


def test_policy_loader_success():
    """Test loading existing trendly_policy.md file."""
    loader = PolicyLoader("data/trendly_policy.md")
    content = loader.load_policy()
    assert content is not None
    assert "Trendly — Shipping & Returns Policy" in content
    assert len(content) > 100


def test_policy_loader_missing_file():
    """Test loading missing file raises ConfigurationException."""
    loader = PolicyLoader("data/non_existent_policy.md")
    with pytest.raises(ConfigurationException) as exc_info:
        loader.load_policy()
    assert "not found" in exc_info.value.message.lower()
