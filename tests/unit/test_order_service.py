"""
Unit tests for OrderService domain service layer.
"""

import pytest
from app.core.exceptions import ValidationException
from app.services.order_service import order_service


def test_lookup_order_success():
    """Test successful order lookup returning validated Pydantic model."""
    order = order_service.lookup_order("TR-4521")
    assert order.order_id == "TR-4521"
    assert order.customer_id == "C-100"
    assert order.shipping_city == "Bengaluru"


def test_lookup_order_missing():
    """Test lookup of non-existent order raising ValidationException."""
    with pytest.raises(ValidationException) as exc_info:
        order_service.lookup_order("TR-9999")
    assert "could not be found" in exc_info.value.message
    assert exc_info.value.code == "VALIDATION_ERROR"


def test_lookup_order_invalid_format():
    """Test lookup with malformed order ID raising ValidationException."""
    with pytest.raises(ValidationException) as exc_info:
        order_service.lookup_order("INVALID_ID")
    assert "Invalid Order ID format" in exc_info.value.message
