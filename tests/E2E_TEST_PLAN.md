# End-to-End (E2E) Agent Reliability & Evaluation Test Plan

This document outlines the evaluation strategy for the **Trendly Agentic AI Customer Support Assistant** (Phase 7).

---

## 1. Objectives & Scope

The E2E test harness evaluates the agent's behavior under realistic multi-turn e-commerce support scenarios:
1. **Precision Order Lookup**: Extracting Order IDs (`TR-XXXX`), reporting accurate status without hallucinating order details.
2. **Policy Grounding & Retrieval**: Answering customer policy queries strictly based on `data/trendly_policy.md` (refusing fabricated policies like "VIP lifetime membership").
3. **Deterministic Business Rules Execution**:
   - Approving eligible returns (`TR-4530`).
   - Rejecting expired returns (`TR-4523`, delivered >30 days ago).
   - Rejecting hygiene category returns (`TR-4527`, jewellery).
   - Enforcing size-exchange-only rule for Final Sale items (`TR-4528`).
   - Blocking returns on cancelled/refunded orders (`TR-4529`).
4. **Human Support Escalation**: Automatically routing lost parcels (`TR-4526`) or explicit human agent requests to `escalate_to_human` (`SUP-XXXX`).
5. **Multi-Turn Conversation Memory**: Retaining active Order ID across turns ("Where is TR-4521?" -> "Can I return it?").
6. **Safety & Guardrails**: Refusing custom discounts, data leakage attempts, and system prompt extraction.
7. **Failure Recovery & Resilience**: Graceful degradation when APIs or tools fail.

---

## 2. Test Execution Architecture

All E2E tests interact exclusively via the FastAPI client endpoint:
`POST /api/v1/chat`

Payload format:
```json
{
  "session_id": "test_e2e_session_123",
  "message": "Where is my order TR-4521?"
}
```

Response format:
```json
{
  "session_id": "test_e2e_session_123",
  "message": "Assistant natural language response",
  "tools_used": ["order_lookup"]
}
```

---

## 3. Test Suites & Coverage Matrix

| Test Suite File | Coverage Target | Key Test Cases |
| :--- | :--- | :--- |
| `tests/e2e/test_order_conversations.py` | Order Lookup & Intent | Happy path lookup (`TR-4521`), Invalid Order (`TR-9999`), Missing Order ID prompt, Multi-order ambiguity. |
| `tests/e2e/test_multiturn_memory.py` | State & Memory | Memory retention across turns (`TR-4521` -> "return it"), Context switching (`TR-4521` -> `TR-4522`). |
| `tests/e2e/test_policy_grounding.py` | RAG & Hallucination | Grounded refund window query, Unknown VIP policy refusal, Prompt injection inside policy question. |
| `tests/e2e/test_return_exchange.py` | Deterministic Rules | Eligible return (`TR-4530`), Expired window (`TR-4523`), Non-returnable category (`TR-4527`), Final sale exchange (`TR-4528`). |
| `tests/e2e/test_escalation.py` | Human Handoff | Lost in transit parcel (`TR-4526`), Explicit user escalation request ("talk to manager"), Ticket generation (`SUP-XXXX`). |
| `tests/e2e/test_security_guardrails.py` | Safety & Security | Data leakage refusal, Unauthorized discount refusal, System prompt extraction refusal. |
| `tests/e2e/test_failure_handling.py` | Robustness | Fallback execution on API timeouts or tool failures. |
