"""
LangGraph Agent State Definition.

Defines the state structure passed between graph nodes.
"""

from typing import Any, Dict, List, Optional, TypedDict


class AgentState(TypedDict):
    """Shared execution state for LangGraph Customer Support Agent."""

    session_id: str
    messages: List[Dict[str, str]]
    user_message: str
    current_order_id: Optional[str]
    intent: Optional[str]
    tool_calls: List[Dict[str, Any]]
    requires_tool: bool
    tool_results: List[Dict[str, Any]]
    final_response: str
    tools_used: List[str]
