"""
Unit tests for GroqClientService with primary and fallback key failover.
"""

from unittest.mock import MagicMock, patch
import pytest
from app.integrations.groq_client import GroqClientService
from groq import RateLimitError


def test_groq_primary_key_success():
    """Test successful completion using primary key."""
    service = GroqClientService(primary_key="gsk_primary_key_12345", fallback_key="gsk_fallback_key_67890")

    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content="Hello customer!"))]

    with patch.object(service, "_get_client_for_key") as mock_get_client:
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_completion
        mock_get_client.return_value = mock_client

        res = service.generate_completion(messages=[{"role": "user", "content": "Hi"}])
        assert res == "Hello customer!"
        mock_get_client.assert_called_with("gsk_primary_key_12345")


def test_groq_fallback_failover_on_primary_failure():
    """Test fallback key failover when primary key fails retries."""
    service = GroqClientService(primary_key="gsk_primary_key_12345", fallback_key="gsk_fallback_key_67890")
    service.max_retries = 1

    mock_fallback_completion = MagicMock()
    mock_fallback_completion.choices = [MagicMock(message=MagicMock(content="Fallback response!"))]

    def client_side_effect(key):
        mock_cli = MagicMock()
        if key == "gsk_primary_key_12345":
            mock_cli.chat.completions.create.side_effect = Exception("Primary Key Expired")
        else:
            mock_cli.chat.completions.create.return_value = mock_fallback_completion
        return mock_cli

    with patch.object(service, "_get_client_for_key", side_effect=client_side_effect):
        res = service.generate_completion(messages=[{"role": "user", "content": "Hi"}])
        assert res == "Fallback response!"
