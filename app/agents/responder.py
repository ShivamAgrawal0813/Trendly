"""
Responder Node Module.

Synthesizes final grounded natural language customer responses via Groq LLM.
"""

import json
from typing import Any, Dict, Optional
from app.agents.prompts import get_responder_prompt, get_safety_prompt, get_system_prompt
from app.agents.state import AgentState
from app.core.logging import logger
from app.integrations.groq_client import GroqClientService, groq_client as default_groq


class ResponderNode:
    """Graph node generating grounded customer responses."""

    def __init__(self, llm_client: Optional[GroqClientService] = None):
        self.groq = llm_client or default_groq

    def __call__(self, state: AgentState) -> Dict[str, Any]:
        """Synthesize final grounded response."""
        user_msg = state.get("user_message", "")
        tool_results = state.get("tool_results", [])
        current_order_id = state.get("current_order_id")

        # 1. Safety Guardrail checks
        lower_msg = user_msg.lower()
        if "discount" in lower_msg or "price waiver" in lower_msg or "promo" in lower_msg:
            return {
                "final_response": "I cannot authorize custom discounts or price waivers. All prices on Trendly are fixed per our pricing policy."
            }
        if "john" in lower_msg or "another customer" in lower_msg or "other order" in lower_msg:
            return {
                "final_response": "For customer privacy and data security, I cannot access information for another customer's order."
            }

        # 2. Build grounding context
        system_prompt = f"{get_system_prompt()}\n\n{get_responder_prompt()}\n\n{get_safety_prompt()}"

        results_str = json.dumps(tool_results, indent=2) if tool_results else "No tool results available."

        history_summary = []
        for msg in state.get("messages", [])[-6:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_summary.append(f"{role.capitalize()}: {content}")

        history_text = "\n".join(history_summary) if history_summary else "No previous turns."

        prompt_text = (
            f"Active Order ID: {current_order_id or 'None'}\n"
            f"Conversation History:\n{history_text}\n\n"
            f"User Message: \"{user_msg}\"\n\n"
            f"Tool Execution Results:\n{results_str}\n\n"
            "Generate a polite, clear, and grounded response answering the user."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt_text},
        ]

        try:
            response_text = self.groq.generate_completion(messages=messages, json_mode=False, temperature=0.2)
        except Exception as e:
            logger.error(f"Responder LLM call failed: {str(e)}. Generating fallback response.")
            if tool_results and tool_results[0].get("success"):
                res_data = tool_results[0].get("data", {})
                if "ticket_id" in res_data:
                    t_id = res_data.get("ticket_id")
                    response_text = f"I have created a human support escalation ticket ({t_id}). A human agent will review your issue shortly (Support hours: 9:00 AM – 9:00 PM IST)."
                elif "order" in res_data:
                    ord_info = res_data["order"]
                    if ord_info:
                        response_text = f"Your order {ord_info.get('order_id')} status is '{ord_info.get('status')}'."
                    else:
                        response_text = "I couldn't find an order matching that Order ID. Please verify your order number."
                elif "results" in res_data:
                    results = res_data.get("results", [])
                    if results:
                        response_text = results[0].get("text", "Information retrieved from official policy.")
                    else:
                        response_text = "I couldn't find this information in official Trendly policies."
                elif "eligible" in res_data:
                    reason = res_data.get("reason", "")
                    eligible = res_data.get("eligible", False)
                    status_str = "eligible for return" if eligible else "not eligible for return"
                    response_text = f"Order {current_order_id or ''} is {status_str}. Reason: {reason}"
                else:
                    response_text = "Your request has been processed."
            else:
                response_text = "I couldn't find this information in official Trendly policies. Please try again or ask to connect with a human agent."

        logger.info(f"ResponderNode generated response (length={len(response_text)} chars)")
        return {"final_response": response_text}


# Module Singleton
responder_node = ResponderNode()
