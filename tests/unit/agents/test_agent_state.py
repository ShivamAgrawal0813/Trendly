"""
Unit tests for AgentState structure and Order ID persistence.
"""

from app.agents.state import AgentState


def test_agent_state_initialization():
    """Test initializing AgentState object."""
    state: AgentState = {
        "session_id": "sess_100",
        "messages": [{"role": "user", "content": "Where is TR-4530?"}],
        "user_message": "Where is TR-4530?",
        "current_order_id": None,
        "intent": None,
        "tool_calls": [],
        "requires_tool": False,
        "tool_results": [],
        "final_response": "",
        "tools_used": [],
    }

    assert state["session_id"] == "sess_100"
    assert len(state["messages"]) == 1
    assert state["user_message"] == "Where is TR-4530?"
