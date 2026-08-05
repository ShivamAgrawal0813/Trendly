"""
Unit tests for ExchangeEligibilityTool and ExchangeActionTool.
"""

from app.tools.implementations.exchange_tool import ExchangeActionTool, ExchangeEligibilityTool


def test_exchange_eligibility_tool():
    """Test size exchange eligibility tool for final sale item TR-4528."""
    tool = ExchangeEligibilityTool()
    res = tool.execute({"order_id": "TR-4528", "sku": "TR-SHR-009", "requested_size": "L"})
    assert res.success is True
    assert res.data["eligible"] is True
    assert res.data["action"] == "exchange_approved"


def test_exchange_action_tool_success():
    """Test executing size exchange action tool."""
    tool = ExchangeActionTool()
    res = tool.execute({"order_id": "TR-4528", "sku": "TR-SHR-009", "requested_size": "L"})
    assert res.success is True
    assert res.data["exchange_id"].startswith("EX-")
    assert res.data["action_type"] == "exchange_created"


def test_exchange_color_attempt_refused():
    """Test attempting color/style exchange via eligibility tool is refused."""
    tool = ExchangeEligibilityTool()
    res = tool.execute({"order_id": "TR-4530", "sku": "TR-KRT-033", "requested_size": "L", "exchange_type": "color"})
    assert res.success is True
    assert res.data["eligible"] is False
    assert "size exchanges only" in res.data["reason"].lower()
