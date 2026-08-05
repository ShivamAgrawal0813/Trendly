/**
 * API Service & Session History Storage Layer for Trendly AI Assistant.
 * Handles HTTP endpoints, multi-session list management, and clean error handling.
 */

const API_BASE_URL = '/api/v1';
const CURRENT_SESSION_KEY = 'trendly_session_id';
const SESSIONS_LIST_KEY = 'trendly_sessions_list';

/**
 * Retrieve current session ID from localStorage or create a new unique session ID.
 */
function getSessionId() {
  let sessionId = localStorage.getItem(CURRENT_SESSION_KEY);
  if (!sessionId) {
    sessionId = createNewSession();
  }
  return sessionId;
}

/**
 * Create a new session ID, set as current, and append to sessions list.
 */
function createNewSession() {
  const sessionId = 'sess_' + Math.random().toString(36).substring(2, 10) + Date.now().toString(36);
  localStorage.setItem(CURRENT_SESSION_KEY, sessionId);

  // Append to sessions list metadata
  saveSessionSummary(sessionId, 'New Conversation', null);
  return sessionId;
}

/**
 * Get all saved session summaries from localStorage.
 */
function getAllSessions() {
  const raw = localStorage.getItem(SESSIONS_LIST_KEY);
  if (!raw) return [];
  try {
    return JSON.parse(raw);
  } catch {
    return [];
  }
}

/**
 * Save or update session metadata summary in localStorage.
 */
function saveSessionSummary(sessionId, title, orderId = null) {
  const sessions = getAllSessions();
  const existingIdx = sessions.findIndex((s) => s.session_id === sessionId);

  const updatedSession = {
    session_id: sessionId,
    title: title || 'Support Inquiry',
    order_id: orderId || (existingIdx >= 0 ? sessions[existingIdx].order_id : null),
    updated_at: new Date().toISOString(),
  };

  if (existingIdx >= 0) {
    sessions[existingIdx] = updatedSession;
  } else {
    sessions.unshift(updatedSession);
  }

  localStorage.setItem(SESSIONS_LIST_KEY, JSON.stringify(sessions));
}

/**
 * Switch active session in localStorage.
 */
function setActiveSession(sessionId) {
  localStorage.setItem(CURRENT_SESSION_KEY, sessionId);
}

/**
 * Send chat message to backend POST /api/v1/chat.
 */
async function sendMessage(message) {
  const sessionId = getSessionId();

  try {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        session_id: sessionId,
        message: message,
      }),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      console.error('API Error Response:', errData);
      throw new Error(errData.error?.message || 'Server error');
    }

    const data = await response.json();

    // Update session title & active order ID in local storage
    let orderMatch = message.match(/TR-\d{4}/i);
    let orderId = orderMatch ? orderMatch[0].toUpperCase() : null;
    let snippet = message.length > 24 ? message.substring(0, 24) + '...' : message;
    saveSessionSummary(sessionId, snippet, orderId);

    return data;
  } catch (error) {
    console.error('Network/API failure:', error);
    return {
      session_id: sessionId,
      message: 'Sorry, Trendly support is temporarily unavailable. Please try again in a moment or ask to speak with a human support agent.',
      tools_used: [],
      error: true,
    };
  }
}

/**
 * Fetch conversation session history from GET /api/v1/chat/history/{session_id}.
 */
async function fetchSessionHistory(sessionId = null) {
  const sid = sessionId || getSessionId();
  try {
    const response = await fetch(`${API_BASE_URL}/chat/history/${sid}`);
    if (!response.ok) {
      return null;
    }
    return await response.json();
  } catch (error) {
    console.warn('Could not fetch session history:', error);
    return null;
  }
}

/**
 * Clear conversation session via DELETE /api/v1/chat/session/{session_id}.
 */
async function clearSession(sessionId = null) {
  const sid = sessionId || getSessionId();

  // Remove from localStorage list
  let sessions = getAllSessions();
  sessions = sessions.filter((s) => s.session_id !== sid);
  localStorage.setItem(SESSIONS_LIST_KEY, JSON.stringify(sessions));

  if (localStorage.getItem(CURRENT_SESSION_KEY) === sid) {
    localStorage.removeItem(CURRENT_SESSION_KEY);
  }

  try {
    await fetch(`${API_BASE_URL}/chat/session/${sid}`, {
      method: 'DELETE',
    });
  } catch (error) {
    console.warn('Error clearing session on server:', error);
  }
}
