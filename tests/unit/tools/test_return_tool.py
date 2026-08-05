"""
Unit tests for ReturnEligibilityTool and ReturnActionTool.
"""

from app.tools.implementations.return_tool import ReturnActionTool, ReturnEligibilityTool


def test_return_eligibility_tool():
    """Test return eligibility tool for TR-4530."""
    tool = ReturnEligibilityTool()
    res = tool.execute({"order_id": "TR-4530", "sku": "TR-KRT-033"})
    assert res.success is True
    assert res.data["eligible"] is True


def test_return_action_tool_success():
    """Test executing return creation action tool."""
    tool = ReturnActionTool()
    res = tool.execute({"order_id": "TR-4530", "sku": "TR-KRT-033", "reason": "size_too_large"})
    assert res.success is True
    assert res.data["return_id"].startswith("RET-")
    assert res.data["refund_channel"] == "original_card"


def test_return_action_tool_denied():
    """Test executing return creation action tool for ineligible order TR-4523."""
    tool = ReturnActionTool()
    res = tool.execute({"order_id": "TR-4523", "sku": "TR-JKT-008", "reason": "change_of_mind"})
    assert res.success is False
    assert "refused" in res.error.lower() or "expired" in res.error.lower()
