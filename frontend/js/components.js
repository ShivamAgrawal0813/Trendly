/**
 * UI Component Renderer for Trendly Chat UI.
 * Parses structured text & tool output to render rich HTML cards and activity indicators.
 */

/**
 * Render a chat message bubble.
 */
function createMessageElement(role, text, timestamp = 'Just now') {
  const msgDiv = document.createElement('div');
  msgDiv.className = `message ${role}-message`;

  const contentDiv = document.createElement('div');
  contentDiv.className = 'message-content';
  contentDiv.innerHTML = formatTextWithMarkdown(text);

  const timeSpan = document.createElement('span');
  timeSpan.className = 'message-time';
  timeSpan.textContent = timestamp;

  msgDiv.appendChild(contentDiv);
  msgDiv.appendChild(timeSpan);
  return msgDiv;
}

/**
 * Format markdown bold text (**text**) into HTML tags.
 */
function formatTextWithMarkdown(text) {
  if (!text) return '';
  let formatted = text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>');
  return `<p>${formatted}</p>`;
}

/**
 * Generate user-friendly progress state indicator based on tools invoked.
 */
function createActivityIndicator(toolsUsed) {
  if (!toolsUsed || toolsUsed.length === 0) return null;

  let activityText = 'Processing request...';
  if (toolsUsed.includes('order_lookup')) {
    activityText = '📦 Checking order status & tracking details...';
  } else if (toolsUsed.includes('policy_search')) {
    activityText = '📖 Searching official Trendly policy documents...';
  } else if (toolsUsed.includes('check_return_eligibility') || toolsUsed.includes('process_return')) {
    activityText = '↩ Evaluating return eligibility rules...';
  } else if (toolsUsed.includes('check_exchange_eligibility') || toolsUsed.includes('process_exchange')) {
    activityText = '🔄 Evaluating size exchange rules...';
  } else if (toolsUsed.includes('escalate_to_human')) {
    activityText = '👤 Creating human support ticket...';
  }

  const pill = document.createElement('div');
  pill.className = 'activity-pill';
  pill.innerHTML = `<span class="pulse-spinner"></span> <span>${activityText}</span>`;
  return pill;
}

/**
 * Parse assistant response text and create rich card HTML components if applicable.
 */
function renderRichCards(text, toolsUsed = []) {
  const container = document.createElement('div');
  let cardHtml = '';

  // 1. Order Status Card detection
  if (toolsUsed.includes('order_lookup')) {
    const orderMatch = text.match(/TR-\d{4}/i);
    const orderId = orderMatch ? orderMatch[0].toUpperCase() : 'TR-XXXX';

    let status = 'In Transit';
    let badgeClass = 'badge-in_transit';

    // Evaluate negative phrases ("not been delivered", "still 'in_transit'", "in transit") first
    if (/not\s+(yet\s+)?delivered|not\s+been\s+delivered|still\s+['"]?in_transit['"]?|in\s+transit/i.test(text)) {
      status = 'In Transit';
      badgeClass = 'badge-in_transit';
    } else if (/status\s+is\s+['"]?delivered['"]?|has\s+been\s+delivered|order\s+is\s+delivered/i.test(text)) {
      status = 'Delivered';
      badgeClass = 'badge-delivered';
    } else if (/delayed/i.test(text)) {
      status = 'Delayed';
      badgeClass = 'badge-delayed';
    } else if (/cancelled/i.test(text)) {
      status = 'Cancelled';
      badgeClass = 'badge-cancelled';
    }

    cardHtml += `
      <div class="rich-card card-order">
        <div class="card-title">📦 Order Status Details</div>
        <div class="card-row">
          <span class="card-label">Order ID:</span>
          <span class="card-value">${orderId}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Status:</span>
          <span class="badge ${badgeClass}">${status}</span>
        </div>
      </div>
    `;
  }

  // 2. Policy Answer Card detection
  if (toolsUsed.includes('policy_search')) {
    cardHtml += `
      <div class="rich-card card-policy">
        <div class="card-title">📖 Trendly Official Policy</div>
        <div class="source-tag">✓ Source: Grounded Official Trendly Policy</div>
      </div>
    `;
  }

  // 3. Return Authorization Card detection
  if (toolsUsed.includes('process_return') || /RET-[A-Z0-9]+/i.test(text)) {
    const retMatch = text.match(/RET-[A-Z0-9]+/i);
    const retId = retMatch ? retMatch[0].toUpperCase() : 'RET-AUTHORIZED';

    cardHtml += `
      <div class="rich-card card-return">
        <div class="card-title">↩ Return Authorization Created</div>
        <div class="card-row">
          <span class="card-label">Return ID:</span>
          <span class="card-value">${retId}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Reverse Pickup:</span>
          <span class="card-value">Scheduled (Next 2 business days)</span>
        </div>
      </div>
    `;
  }

  // 4. Size Exchange Card detection
  if (toolsUsed.includes('process_exchange') || /EX-[A-Z0-9]+/i.test(text)) {
    const exMatch = text.match(/EX-[A-Z0-9]+/i);
    const exId = exMatch ? exMatch[0].toUpperCase() : 'EX-AUTHORIZED';

    cardHtml += `
      <div class="rich-card card-exchange">
        <div class="card-title">🔄 Size Exchange Authorization</div>
        <div class="card-row">
          <span class="card-label">Exchange ID:</span>
          <span class="card-value">${exId}</span>
        </div>
      </div>
    `;
  }

  // 5. Human Escalation Ticket Card detection
  if (toolsUsed.includes('escalate_to_human') || /SUP-[A-Z0-9]+/i.test(text)) {
    const supMatch = text.match(/SUP-[A-Z0-9]+/i);
    const supId = supMatch ? supMatch[0].toUpperCase() : 'SUP-TICKET';

    cardHtml += `
      <div class="rich-card card-escalation">
        <div class="card-title">👤 Human Support Ticket Created</div>
        <div class="card-row">
          <span class="card-label">Ticket ID:</span>
          <span class="card-value">${supId}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Support Hours:</span>
          <span class="card-value">9:00 AM – 9:00 PM IST (7 days)</span>
        </div>
      </div>
    `;
  }

  container.innerHTML = cardHtml;
  return container;
}
