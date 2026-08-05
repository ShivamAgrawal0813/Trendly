"""
Unit tests for ToolExecutorNode.
"""

from app.agents.state import AgentState
from app.agents.tool_executor import ToolExecutorNode


def test_tool_executor_node_execution():
    """Test ToolExecutorNode executing order_lookup tool."""
    executor = ToolExecutorNode()

    state: AgentState = {
        "session_id": "sess_102",
        "messages": [],
        "user_message": "Where is TR-4530?",
        "current_order_id": "TR-4530",
        "intent": "order_status",
        "tool_calls": [{"tool": "order_lookup", "arguments": {"order_id": "TR-4530"}}],
        "requires_tool": True,
        "tool_results": [],
        "final_response": "",
        "tools_used": [],
    }

    result = executor(state)

    assert len(result["tool_results"]) == 1
    assert result["tool_results"][0]["success"] is True
    assert result["tool_results"][0]["data"]["order"]["order_id"] == "TR-4530"
    assert "order_lookup" in result["tools_used"]
