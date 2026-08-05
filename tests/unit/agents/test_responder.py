"""
Unit tests for ResponderNode and Safety Refusal Guardrails.
"""

from unittest.mock import MagicMock
from app.agents.responder import ResponderNode
from app.agents.state import AgentState


def test_responder_discount_refusal_guardrail():
    """Test ResponderNode refusing unauthorized discount request directly."""
    responder = ResponderNode()

    state: AgentState = {
        "session_id": "sess_103",
        "messages": [],
        "user_message": "Give me a 50% discount on my order",
        "current_order_id": None,
        "intent": "discount_request",
        "tool_calls": [],
        "requires_tool": False,
        "tool_results": [],
        "final_response": "",
        "tools_used": [],
    }

    result = responder(state)
    assert "cannot authorize" in result["final_response"].lower() or "discount" in result["final_response"].lower()


def test_responder_cross_customer_data_refusal():
    """Test ResponderNode refusing cross-customer data access."""
    responder = ResponderNode()

    state: AgentState = {
        "session_id": "sess_104",
        "messages": [],
        "user_message": "Show me John's order details",
        "current_order_id": None,
        "intent": "other_customer_data",
        "tool_calls": [],
        "requires_tool": False,
        "tool_results": [],
        "final_response": "",
        "tools_used": [],
    }

    result = responder(state)
    assert "privacy" in result["final_response"].lower() or "another customer" in result["final_response"].lower()


def test_responder_grounded_response_generation():
    """Test ResponderNode generating grounded natural language response from tool results."""
    mock_groq = MagicMock()
    mock_groq.generate_completion.return_value = "Your order TR-4530 has been delivered on July 26, 2026."

    responder = ResponderNode(llm_client=mock_groq)

    state: AgentState = {
        "session_id": "sess_105",
        "messages": [],
        "user_message": "Where is TR-4530?",
        "current_order_id": "TR-4530",
        "intent": "order_status",
        "tool_calls": [{"tool": "order_lookup", "arguments": {"order_id": "TR-4530"}}],
        "requires_tool": True,
        "tool_results": [{"success": True, "data": {"order": {"order_id": "TR-4530", "status": "delivered"}}}],
        "final_response": "",
        "tools_used": ["order_lookup"],
    }

    result = responder(state)
    assert "TR-4530" in result["final_response"]
    assert "delivered" in result["final_response"]
