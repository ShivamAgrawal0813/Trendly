"""
Unit tests for SessionManager in-memory session store.
"""

from app.services.session_manager import session_manager


def test_create_session():
    """Test creating a new session."""
    session = session_manager.create_session()
    assert session is not None
    assert session.session_id.startswith("sess_")
    assert len(session.messages) == 0


def test_get_or_create_session():
    """Test retrieving existing or creating missing session."""
    sid = "custom_test_session_001"
    session1 = session_manager.get_or_create_session(sid)
    assert session1.session_id == sid

    session2 = session_manager.get_or_create_session(sid)
    assert session2.session_id == sid
    assert session1 == session2


def test_add_message_and_automatic_order_extraction():
    """Test adding messages and automatic Order ID extraction."""
    sid = "session_auto_extract_test"
    session_manager.create_session(sid)

    # Adding message with embedded Order ID
    session_manager.add_message(sid, "user", "Where is my order TR-4521?")

    session = session_manager.get_session(sid)
    assert len(session.messages) == 1
    assert session.messages[0].role == "user"
    assert session.messages[0].content == "Where is my order TR-4521?"
    assert session.current_order_id == "TR-4521", "User message containing TR-4521 should automatically set current_order_id"


def test_update_order_context():
    """Test explicitly updating order context."""
    sid = "session_update_order_test"
    session_manager.create_session(sid)
    session_manager.update_order_context(sid, "TR-4530")

    session = session_manager.get_session(sid)
    assert session.current_order_id == "TR-4530"


def test_clear_session():
    """Test deleting an active session."""
    sid = "session_to_delete"
    session_manager.create_session(sid)
    assert session_manager.get_session(sid) is not None

    deleted = session_manager.clear_session(sid)
    assert deleted is True
    assert session_manager.get_session(sid) is None
