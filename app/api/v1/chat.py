"""
Chat & Session API Controller Endpoints.

Handles multi-turn conversational chat messages by invoking the compiled LangGraph agent.
"""

from fastapi import APIRouter
from app.agents import AgentState, agent_app
from app.core.exceptions import ValidationException
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.schemas.session import SessionDeleteResponse, SessionHistoryResponse
from app.services.session_manager import session_manager

router = APIRouter(prefix="/chat", tags=["Chat & Sessions"])


@router.post("", response_model=ChatResponse)
async def process_chat_message(request: ChatRequest) -> ChatResponse:
    """
    Process multi-turn chat message via LangGraph Customer Support Agent.
    """
    if not request.message or not request.message.strip():
        raise ValidationException(
            message="Message string cannot be empty.",
            details={"message": request.message},
        )

    # 1. Retrieve or create session
    session = session_manager.get_or_create_session(session_id=request.session_id)

    # 2. Add incoming user message to session history (triggers auto order_id extraction)
    session = session_manager.add_message(session_id=request.session_id, role="user", content=request.message)

    # 3. Construct initial AgentState for LangGraph execution
    initial_state: AgentState = {
        "session_id": session.session_id,
        "messages": [m.model_dump() for m in session.messages],
        "user_message": request.message,
        "current_order_id": session.current_order_id,
        "intent": None,
        "tool_calls": [],
        "requires_tool": False,
        "tool_results": [],
        "final_response": "",
        "tools_used": [],
    }

    # 4. Execute LangGraph StateGraph agent
    final_state = agent_app.invoke(initial_state)

    final_msg = final_state.get("final_response", "I'm sorry, I could not generate a response.")
    tools_used = final_state.get("tools_used", [])
    updated_order_id = final_state.get("current_order_id")

    # 5. Persist assistant response and updated Order ID to session manager
    session_manager.add_message(session_id=session.session_id, role="assistant", content=final_msg)
    if updated_order_id:
        session_manager.update_order_context(session_id=session.session_id, order_id=updated_order_id)

    return ChatResponse(
        session_id=session.session_id,
        message=final_msg,
        tools_used=tools_used,
    )


@router.get("/history/{session_id}", response_model=SessionHistoryResponse)
async def get_session_history(session_id: str) -> SessionHistoryResponse:
    """Retrieve conversation message history and active order context for a session."""
    session = session_manager.get_session(session_id)
    if not session:
        raise ValidationException(
            message=f"Session '{session_id}' not found.",
            details={"session_id": session_id, "reason": "NOT_FOUND"},
        )

    return SessionHistoryResponse(
        session_id=session.session_id,
        current_order_id=session.current_order_id,
        messages=session.messages,
    )


@router.delete("/session/{session_id}", response_model=SessionDeleteResponse)
async def clear_session(session_id: str) -> SessionDeleteResponse:
    """Clear and delete an active conversation session from memory."""
    success = session_manager.clear_session(session_id)
    if not success:
        raise ValidationException(
            message=f"Session '{session_id}' not found.",
            details={"session_id": session_id, "reason": "NOT_FOUND"},
        )

    return SessionDeleteResponse(
        status="success",
        message=f"Session '{session_id}' successfully cleared.",
    )
