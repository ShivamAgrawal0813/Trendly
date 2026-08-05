"""
Human Escalation Service Layer.

Generates support ticket and structured handoff summary for human support agents.
"""

import uuid
from typing import List, Optional
from app.core.logging import logger
from app.schemas.escalation_schema import EscalationResult


class EscalationService:
    """Service generating tickets and summaries for human support agent handoffs."""

    def create_escalation(
        self,
        customer_issue: str,
        order_id: Optional[str] = None,
        previous_actions: Optional[List[str]] = None,
        reason: str = "human_request",
    ) -> EscalationResult:
        """
        Generate human handoff ticket with comprehensive summary.
        """
        ticket_id = f"SUP-{uuid.uuid4().hex[:6].upper()}"
        actions_str = ", ".join(previous_actions) if previous_actions else "Initial inquiry"

        # Determine recommended next step based on reason
        reason_clean = reason.lower()
        if "lost_parcel" in reason_clean or "lost_in_transit" in reason_clean:
            recommended = "Verify carrier tracking log. Issue free replacement or full refund per customer choice (Policy section 1.6)."
        elif "cod" in reason_clean or "bank" in reason_clean:
            recommended = "Send secure bank detail collection link for Cash-On-Delivery refund (Policy section 3.3)."
        elif "second_exchange" in reason_clean:
            recommended = "Review customer account history and approve second size exchange request."
        else:
            recommended = "Review customer request and conversation history to assist customer directly."

        summary_text = (
            f"=== TRENDLY HUMAN AGENT HANDOFF TICKET [{ticket_id}] ===\n"
            f"• Customer Issue: {customer_issue}\n"
            f"• Associated Order ID: {order_id or 'N/A'}\n"
            f"• Previous Actions Attempted: {actions_str}\n"
            f"• Reason for Escalation: {reason}\n"
            f"• Recommended Next Step: {recommended}\n"
            f"• Operating Support Hours: 9:00 AM – 9:00 PM IST, 7 days a week"
        )

        logger.info(f"Generated human support escalation ticket {ticket_id} (Reason: {reason})")
        return EscalationResult(
            ticket_id=ticket_id,
            summary=summary_text,
            reason=reason,
            status="escalated",
            support_hours="9:00 AM – 9:00 PM IST, 7 days a week",
        )


# Singleton Instance
escalation_service = EscalationService()
