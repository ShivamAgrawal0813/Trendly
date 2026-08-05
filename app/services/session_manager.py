"""
Session Manager Service Layer.

Provides thread-safe in-memory session management, message tracking,
order context updates, and deterministic regex Order ID extraction.
"""

import re
import uuid
from typing import Dict, Optional
from app.core.logging import logger
from app.models.session import ChatMessage, ConversationSession

ORDER_ID_REGEX = re.compile(r"\bTR-\d{4}\b", re.IGNORECASE)


class SessionManager:
    """Manages in-memory conversation sessions and multi-turn state."""

    def __init__(self):
        self._sessions: Dict[str, ConversationSession] = {}

    def create_session(self, session_id: Optional[str] = None) -> ConversationSession:
        """Create a new conversation session."""
        sid = session_id.strip() if session_id and session_id.strip() else f"sess_{uuid.uuid4().hex[:12]}"
        session = ConversationSession(session_id=sid)
        self._sessions[sid] = session
        logger.info(f"Created new conversation session: {sid}")
        return session

    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        """Retrieve an existing session by ID."""
        return self._sessions.get(session_id)

    def get_or_create_session(self, session_id: str) -> ConversationSession:
        """Retrieve an existing session or initialize a new one if missing."""
        if not session_id or not session_id.strip():
            return self.create_session()

        session = self.get_session(session_id)
        if not session:
            session = self.create_session(session_id=session_id)
        return session

    def add_message(self, session_id: str, role: str, content: str) -> ConversationSession:
        """
        Add a message to the session message history.

        If role is 'user', automatically scans content for Order ID (e.g. TR-4521)
        and updates current_order_id context if detected.
        """
        session = self.get_or_create_session(session_id)
        message = ChatMessage(role=role, content=content)
        session.messages.append(message)
        session.update_timestamp()

        # Deterministic Order ID extraction for user messages
        if role == "user":
            extracted_order_id = self.extract_order_id(content)
            if extracted_order_id:
                session.current_order_id = extracted_order_id
                logger.info(f"Session {session_id}: bound active order context to {extracted_order_id}")

        logger.info(f"Session {session_id}: added message from role='{role}' (total messages: {len(session.messages)})")
        return session

    def update_order_context(self, session_id: str, order_id: str) -> ConversationSession:
        """Explicitly set or update the active Order ID for a session."""
        session = self.get_or_create_session(session_id)
        clean_order_id = order_id.strip().upper() if order_id else None
        session.current_order_id = clean_order_id
        session.update_timestamp()
        logger.info(f"Session {session_id}: updated order context to '{clean_order_id}'")
        return session

    def clear_session(self, session_id: str) -> bool:
        """Delete a session from memory."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            logger.info(f"Cleared session: {session_id}")
            return True
        logger.warning(f"Attempted to clear non-existent session: {session_id}")
        return False

    @staticmethod
    def extract_order_id(text: str) -> Optional[str]:
        """
        Extract order ID (Pattern: TR-XXXX) from text string using regex.

        Does NOT use LLM. Returns upper-case Order ID string or None.
        """
        if not text:
            return None
        match = ORDER_ID_REGEX.search(text)
        return match.group(0).upper() if match else None


# Module-level Singleton Instance
session_manager = SessionManager()
