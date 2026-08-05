"""
Unit tests for PlannerNode.
"""

from unittest.mock import MagicMock
from app.agents.planner import PlannerNode
from app.agents.state import AgentState


def test_planner_node_tool_selection():
    """Test PlannerNode selecting order_lookup tool for Order TR-4530."""
    mock_groq = MagicMock()
    mock_groq.generate_completion.return_value = '{"intent": "order_status", "requires_tool": true, "tool_calls": [{"tool": "order_lookup", "arguments": {"order_id": "TR-4530"}}]}'

    planner = PlannerNode(llm_client=mock_groq)

    state: AgentState = {
        "session_id": "sess_101",
        "messages": [],
        "user_message": "Where is my order TR-4530?",
        "current_order_id": None,
        "intent": None,
        "tool_calls": [],
        "requires_tool": False,
        "tool_results": [],
        "final_response": "",
        "tools_used": [],
    }

    result = planner(state)

    assert result["current_order_id"] == "TR-4530"
    assert result["intent"] == "order_status"
    assert result["requires_tool"] is True
    assert len(result["tool_calls"]) == 1
    assert result["tool_calls"][0]["tool"] == "order_lookup"
