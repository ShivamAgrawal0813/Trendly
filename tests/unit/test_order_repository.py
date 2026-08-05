"""
Unit tests for OrderRepository data access layer.
"""

from app.repositories.order_repository import OrderRepository, order_repository


def test_order_repository_loads_dataset():
    """Verify repository loads orders from orders.json on initialization."""
    orders = order_repository.get_all_orders()
    assert len(orders) > 0, "Order repository should load orders from orders.json"


def test_get_order_valid():
    """Test looking up a known valid order ID."""
    order = order_repository.get_order("TR-4521")
    assert order is not None
    assert order.order_id == "TR-4521"
    assert order.customer_id == "C-100"
    assert order.status == "in_transit"
    assert len(order.items) == 1
    assert order.items[0].sku == "TR-DRS-014"


def test_get_order_invalid():
    """Test looking up an order ID that does not exist."""
    order = order_repository.get_order("TR-9999")
    assert order is None


def test_get_customer_orders():
    """Test fetching all orders for a specific customer."""
    customer_orders = order_repository.get_customer_orders("C-100")
    assert len(customer_orders) >= 3
    for order in customer_orders:
        assert order.customer_id == "C-100"


def test_exists():
    """Test order existence check."""
    assert order_repository.exists("TR-4521") is True
    assert order_repository.exists("TR-0000") is False
