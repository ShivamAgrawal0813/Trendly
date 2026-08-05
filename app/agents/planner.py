"""
Planner Node Module.

Analyzes user message, extracts/persists Order ID, and outputs structured tool calls JSON.
"""

import json
import re
from typing import Any, Dict, List, Optional
from app.agents.prompts import get_planner_prompt, get_system_prompt
from app.agents.state import AgentState
from app.core.logging import logger
from app.integrations.groq_client import GroqClientService, groq_client as default_groq

ORDER_ID_REGEX = re.compile(r"\b(TR-\d{4})\b", re.IGNORECASE)


class PlannerNode:
    """Planner node determining intent and tool selection via Groq LLM."""

    def __init__(self, llm_client: Optional[GroqClientService] = None):
        self.groq = llm_client or default_groq

    def _extract_order_id(self, text: str) -> Optional[str]:
        """Extract Order ID matching pattern TR-XXXX."""
        if not text:
            return None
        match = ORDER_ID_REGEX.search(text)
        return match.group(1).upper() if match else None

    def __call__(self, state: AgentState) -> Dict[str, Any]:
        """Execute planner node analysis."""
        user_msg = state.get("user_message", "")
        current_order_id = state.get("current_order_id")

        # 1. Extract Order ID from message
        extracted_id = self._extract_order_id(user_msg)
        active_order_id = extracted_id or current_order_id

        # 2. Build system & prompt messages
        system_prompt = f"{get_system_prompt()}\n\n{get_planner_prompt()}"
        history_summary = []
        for msg in state.get("messages", [])[-6:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_summary.append(f"{role.capitalize()}: {content}")

        history_text = "\n".join(history_summary) if history_summary else "No previous turns."

        prompt_text = (
            f"Active Order ID: {active_order_id or 'None'}\n"
            f"Conversation History:\n{history_text}\n\n"
            f"Current User Message: \"{user_msg}\"\n\n"
            "Analyze intent and output tool selection JSON object per Planner instructions."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt_text},
        ]

        intent = "general_inquiry"
        tool_calls: List[Dict[str, Any]] = []
        requires_tool = False

        try:
            raw_json = self.groq.generate_completion(messages=messages, json_mode=True, temperature=0.0)
            data = json.loads(raw_json)

            intent = data.get("intent", "general_inquiry")
            requires_tool = bool(data.get("requires_tool", False))
            raw_calls = data.get("tool_calls", [])

            if isinstance(raw_calls, list):
                for tc in raw_calls:
                    if isinstance(tc, dict) and "tool" in tc:
                        tool_name = tc["tool"]
                        args = tc.get("arguments", {})
                        # Ensure active_order_id is injected into tool args if order-related tool
                        if active_order_id and "order_id" not in args and tool_name in [
                            "order_lookup", "check_return_eligibility", "process_return",
                            "check_exchange_eligibility", "process_exchange"
                        ]:
                            args["order_id"] = active_order_id
                        tool_calls.append({"tool": tool_name, "arguments": args})

        except Exception as e:
            logger.warning(f"Planner LLM JSON generation failed: {str(e)}. Using fallback heuristic planner.")
            # Fallback heuristic planner
            lower_msg = user_msg.lower()
            if any(k in lower_msg for k in ["escalate", "manager", "human", "agent", "representative", "talk", "damaged", "defective", "broken", "lost"]):
                intent = "human_escalation"
                requires_tool = True
                tool_calls.append({
                    "tool": "escalate_to_human",
                    "arguments": {
                        "customer_issue": user_msg,
                        "order_id": active_order_id,
                        "reason": "customer_reported_damaged_or_lost_parcel"
                    }
                })
            elif "policy" in lower_msg or "window" in lower_msg or "shipping" in lower_msg or "how long" in lower_msg:
                intent = "policy_query"
                requires_tool = True
                tool_calls.append({"tool": "policy_search", "arguments": {"query": user_msg}})
            elif "exchange" in lower_msg or "size" in lower_msg:
                intent = "exchange_inquiry"
                requires_tool = True
                tool_calls.append({
                    "tool": "check_exchange_eligibility",
                    "arguments": {"order_id": active_order_id, "requested_size": "L"}
                })
            elif "return" in lower_msg or "send back" in lower_msg:
                intent = "return_inquiry"
                requires_tool = True
                tool_calls.append({
                    "tool": "check_return_eligibility",
                    "arguments": {"order_id": active_order_id}
                })
            elif active_order_id or ("order" in lower_msg or "status" in lower_msg or "where" in lower_msg or "track" in lower_msg or "check" in lower_msg):
                intent = "order_status"
                requires_tool = True
                tool_calls.append({"tool": "order_lookup", "arguments": {"order_id": active_order_id}})

        logger.info(f"PlannerNode complete: intent='{intent}', active_order_id='{active_order_id}', tools_planned={len(tool_calls)}")

        return {
            "current_order_id": active_order_id,
            "intent": intent,
            "tool_calls": tool_calls,
            "requires_tool": len(tool_calls) > 0,
        }


# Module Singleton
planner_node = PlannerNode()
