"""
Unit tests for OrderLookupTool.
"""

from app.tools.implementations.order_tool import OrderLookupTool


def test_order_lookup_tool_valid():
    """Test looking up valid order via OrderLookupTool."""
    tool = OrderLookupTool()
    res = tool.execute({"order_id": "TR-4521"})
    assert res.success is True
    assert res.data["order"]["order_id"] == "TR-4521"
    assert res.data["order"]["customer_id"] == "C-100"


def test_order_lookup_tool_invalid():
    """Test looking up missing order via OrderLookupTool."""
    tool = OrderLookupTool()
    res = tool.execute({"order_id": "TR-9999"})
    assert res.success is False
    assert "could not be found" in res.error
