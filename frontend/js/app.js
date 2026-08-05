/**
 * Main Controller Script for Trendly AI Customer Support Workspace.
 * Manages UI interactions, form submission, sidebar past conversations, and session switching.
 */

document.addEventListener('DOMContentLoaded', () => {
  const chatWindow = document.getElementById('chatWindow');
  const chatForm = document.getElementById('chatForm');
  const userMessageInput = document.getElementById('userMessage');
  const sendBtn = document.getElementById('sendBtn');
  const clearSessionBtn = document.getElementById('clearSessionBtn');
  const newChatBtn = document.getElementById('newChatBtn');
  const sessionBadge = document.getElementById('sessionBadge');
  const sessionsList = document.getElementById('sessionsList');
  const sidebar = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const quickButtons = document.querySelectorAll('.quick-btn');

  // 1. Initialize Active Session & Sidebar
  let activeSessionId = getSessionId();
  updateHeaderBadge(activeSessionId);
  renderSessionsSidebar();
  restoreHistory(activeSessionId);

  // 2. Sidebar Toggle Handler
  if (sidebarToggle) {
    sidebarToggle.addEventListener('click', () => {
      sidebar.classList.toggle('collapsed');
    });
  }

  // 3. New Chat Button Handler
  if (newChatBtn) {
    newChatBtn.addEventListener('click', () => {
      const newSid = createNewSession();
      activeSessionId = newSid;
      updateHeaderBadge(newSid);
      renderSessionsSidebar();
      resetChatWindow();
    });
  }

  // 4. Quick Action Buttons Click Handler
  quickButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const promptText = btn.getAttribute('data-prompt');
      if (promptText) {
        userMessageInput.value = promptText;
        userMessageInput.focus();
      }
    });
  });

  // 5. Form Submit Handler
  chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const text = userMessageInput.value.trim();
    if (!text) return;

    // Append user message bubble immediately
    appendUserMessage(text);
    userMessageInput.value = '';

    // Disable input while processing
    setInputState(false);

    // Append temporary activity indicator
    const tempPill = document.createElement('div');
    tempPill.className = 'activity-pill';
    tempPill.id = 'tempPill';
    tempPill.innerHTML = `<span class="pulse-spinner"></span> <span>Consulting Trendly AI Assistant...</span>`;
    chatWindow.appendChild(tempPill);
    scrollToBottom();

    // Call Backend API
    const response = await sendMessage(text);

    // Remove temp indicator
    const existingPill = document.getElementById('tempPill');
    if (existingPill) existingPill.remove();

    // Append assistant response
    appendAssistantResponse(response.message, response.tools_used || []);

    // Refresh sessions sidebar to show updated title/snippet
    renderSessionsSidebar();

    // Re-enable input
    setInputState(true);
    userMessageInput.focus();
  });

  // 6. Clear Active Session Handler
  if (clearSessionBtn) {
    clearSessionBtn.addEventListener('click', async () => {
      if (confirm('Are you sure you want to clear this active chat session?')) {
        await clearSession(activeSessionId);
        const newSid = createNewSession();
        activeSessionId = newSid;
        updateHeaderBadge(newSid);
        renderSessionsSidebar();
        resetChatWindow();
      }
    });
  }

  /**
   * Render Past Conversations List in Sidebar.
   */
  function renderSessionsSidebar() {
    if (!sessionsList) return;
    const sessions = getAllSessions();
    sessionsList.innerHTML = '';

    if (sessions.length === 0) {
      sessionsList.innerHTML = `<div style="padding: 1rem; font-size: 0.8rem; color: #64748b;">No past conversations yet.</div>`;
      return;
    }

    sessions.forEach((s) => {
      const item = document.createElement('div');
      item.className = `session-item ${s.session_id === activeSessionId ? 'active' : ''}`;

      const metaText = s.order_id ? `Order: ${s.order_id}` : formatShortDate(s.updated_at);

      item.innerHTML = `
        <div class="session-info">
          <span class="session-title">${escapeHtml(s.title || 'Conversation')}</span>
          <span class="session-meta">${metaText}</span>
        </div>
        <button class="session-delete-btn" title="Delete Session">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="3 6 5 6 21 6"></polyline>
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
          </svg>
        </button>
      `;

      // Session item click -> Switch Active Session
      item.addEventListener('click', (e) => {
        if (e.target.closest('.session-delete-btn')) return; // Ignore if delete clicked
        setActiveSession(s.session_id);
        activeSessionId = s.session_id;
        updateHeaderBadge(s.session_id);
        renderSessionsSidebar();
        restoreHistory(s.session_id);
      });

      // Delete session click
      const deleteBtn = item.querySelector('.session-delete-btn');
      deleteBtn.addEventListener('click', async (e) => {
        e.stopPropagation();
        await clearSession(s.session_id);
        if (s.session_id === activeSessionId) {
          const newSid = createNewSession();
          activeSessionId = newSid;
          updateHeaderBadge(newSid);
          resetChatWindow();
        }
        renderSessionsSidebar();
      });

      sessionsList.appendChild(item);
    });
  }

  /**
   * Update Header Badge with active session ID.
   */
  function updateHeaderBadge(sessionId) {
    if (sessionBadge) {
      sessionBadge.textContent = `Session: ${sessionId.substring(0, 12)}...`;
    }
  }

  /**
   * Reset Chat Window to default greeting.
   */
  function resetChatWindow() {
    chatWindow.innerHTML = `
      <div class="message assistant-message">
        <div class="message-content">
          <p>Hello! Welcome to <strong>Trendly Customer Support</strong>. 👋</p>
          <p>I can help you track orders, check return or size exchange eligibility, explain official policy rules, or connect you with human support.</p>
        </div>
        <span class="message-time">Just now</span>
      </div>
    `;
    scrollToBottom();
  }

  /**
   * Restore conversation history for a given session ID.
   */
  async function restoreHistory(sessionId) {
    const historyData = await fetchSessionHistory(sessionId);
    if (!historyData || !historyData.messages || historyData.messages.length === 0) {
      resetChatWindow();
      return;
    }

    chatWindow.innerHTML = '';
    historyData.messages.forEach((msg) => {
      if (msg.role === 'user') {
        const el = createMessageElement('user', msg.content, formatIsoTime(msg.timestamp));
        chatWindow.appendChild(el);
      } else if (msg.role === 'assistant') {
        const el = createMessageElement('assistant', msg.content, formatIsoTime(msg.timestamp));
        const cardsEl = renderRichCards(msg.content, []);
        if (cardsEl && cardsEl.children.length > 0) {
          el.querySelector('.message-content').appendChild(cardsEl);
        }
        chatWindow.appendChild(el);
      }
    });

    scrollToBottom();
  }

  function appendUserMessage(text) {
    const el = createMessageElement('user', text);
    chatWindow.appendChild(el);
    scrollToBottom();
  }

  function appendAssistantResponse(text, toolsUsed = []) {
    const activityPill = createActivityIndicator(toolsUsed);
    if (activityPill) {
      chatWindow.appendChild(activityPill);
    }

    const msgEl = createMessageElement('assistant', text);
    const cardsEl = renderRichCards(text, toolsUsed);
    if (cardsEl && cardsEl.children.length > 0) {
      msgEl.querySelector('.message-content').appendChild(cardsEl);
    }

    chatWindow.appendChild(msgEl);
    scrollToBottom();
  }

  function setInputState(enabled) {
    userMessageInput.disabled = !enabled;
    sendBtn.disabled = !enabled;
  }

  function scrollToBottom() {
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  function formatShortDate(isoStr) {
    if (!isoStr) return 'Recent';
    try {
      const d = new Date(isoStr);
      return d.toLocaleDateString([], { month: 'short', day: 'numeric' });
    } catch {
      return 'Recent';
    }
  }

  function formatIsoTime(isoStr) {
    if (!isoStr) return 'Just now';
    try {
      const date = new Date(isoStr);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
      return 'Just now';
    }
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
});
