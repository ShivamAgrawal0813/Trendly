"""
Unit tests for EscalationTool.
"""

from app.tools.implementations.escalation_tool import EscalationTool


def test_escalation_tool_summary_generation():
    """Test EscalationTool ticket creation and summary format."""
    tool = EscalationTool()
    res = tool.execute(
        {
            "customer_issue": "Carrier marked parcel as lost in transit",
            "order_id": "TR-4526",
            "reason": "lost_parcel",
            "previous_actions": ["Order Lookup (TR-4526)"],
        }
    )

    assert res.success is True
    assert res.data["ticket_id"].startswith("SUP-")
    assert res.data["status"] == "escalated"

    summary = res.data["summary"]
    assert "TR-4526" in summary
    assert "Customer Issue:" in summary
    assert "Previous Actions Attempted:" in summary
    assert "Reason for Escalation:" in summary
    assert "Recommended Next Step:" in summary
