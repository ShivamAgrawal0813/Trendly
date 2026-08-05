"""
Unit tests for deterministic Order ID regex extraction.
"""

from app.services.session_manager import SessionManager


def test_extract_valid_order_id():
    """Test extracting standard Order IDs from user text."""
    text1 = "Where is my order TR-4521?"
    assert SessionManager.extract_order_id(text1) == "TR-4521"

    text2 = "Check status of TR-4530 please"
    assert SessionManager.extract_order_id(text2) == "TR-4530"


def test_extract_lowercase_order_id():
    """Test extracting lower-case order ID converting to uppercase."""
    text = "Can I return tr-4528?"
    assert SessionManager.extract_order_id(text) == "TR-4528"


def test_extract_no_order_id_found():
    """Test handling utterances without Order IDs."""
    text1 = "What is your return policy?"
    assert SessionManager.extract_order_id(text1) is None

    text2 = "I need help with my account"
    assert SessionManager.extract_order_id(text2) is None
