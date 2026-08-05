# Trendly Agentic AI Support Assistant — Solution Note

## 1. Problem Understanding

Customer support in e-commerce fashion retail requires balancing **customer experience**, **speed**, and **strict adherence to business policy**. 

Automating customer support through Large Language Models (LLMs) introduces critical challenges:
- **Hallucination Risk**: LLMs may fabricate delivery dates, non-existent tracking numbers, or unauthorized refund policies.
- **Policy Compliance Risk**: Return windows (30 calendar days), hygiene category restrictions (innerwear/jewellery), and final sale item rules must be enforced with 100% mathematical precision.
- **Multi-Turn Context Tracking**: Customers expect the assistant to remember their Order ID across turns without asking repeatedly.
- **Human Handoff**: Complex issues (lost packages, COD bank refunds) must seamlessly escalate to human support agents.

To solve these challenges, the **Trendly AI Support Assistant** employs a hybrid architecture combining **LangGraph Agentic Orchestration**, **Qdrant Vector Policy RAG**, and a **Pure Python Business Engine**.

---

## 2. Architecture & Agent Workflow

```text
┌─────────────────┐       ┌─────────────────┐       ┌────────────────────────┐
│  Web Workspace  │  ───> │   FastAPI Core  │  ───> │  LangGraph Agent Graph │
│  (Frontend UI)  │  <─── │   REST Endpoint │  <─── │ (StateGraph Topology)  │
└─────────────────┘       └─────────────────┘       └───────────┬────────────┘
                                                                │
                                                                ▼
                                                    ┌────────────────────────┐
                                                    │   StateGraph Nodes:    │
                                                    │ 1. PlannerNode (Groq)  │
                                                    │ 2. RouterNode          │
                                                    │ 3. ToolExecutorNode    │
                                                    │ 4. ResponderNode (Groq)│
                                                    └───────────┬────────────┘
                                                                │
                                                                ▼
                                                    ┌────────────────────────┐
                                                    │  Tools & Business DB:  │
                                                    │ - OrderRepository      │
                                                    │ - Qdrant Policy RAG    │
                                                    │ - EligibilityEngine    │
                                                    │ - Action Services      │
                                                    └────────────────────────┘
```

### Graph Execution Workflow:
1. **PlannerNode**: Analyzes user message + active Order ID + conversation history. Generates structured tool selection JSON via Groq LLM.
2. **RouterNode**: Evaluates planned tools. Routes to `ToolExecutorNode` if tools are required, or directly to `ResponderNode` if direct answer.
3. **ToolExecutorNode**: Calls tools via thread-safe `ToolRegistry` (Order Lookup, Policy RAG, Return/Exchange Engine, Escalation).
4. **ResponderNode**: Receives exact tool results. Synthesizes a grounded natural language customer response using Groq LLM.

---

## 3. Key Design Decisions

### 3.1 Why LangGraph?
- **Explicit State Management**: Maintains `AgentState` TypedDict explicitly across nodes.
- **Fine-Grained Execution Control**: Provides cyclic/acyclic graph topology, conditional branching, and deterministic node execution, unlike monolithic chat completion loops.
- **Production Observability**: Clear node-by-node auditability for debugging tool selection.

### 3.2 Why Retrieval-Augmented Generation (RAG)?
- **Zero Hallucination**: Policy questions are answered strictly using retrieved text chunks from `trendly_policy.md` indexed in Qdrant Cloud.
- **Up-to-Date Policy Alignment**: Updating policy docs updates vector embeddings without retraining LLMs.

### 3.3 Why Deterministic Python Rules Engine (`EligibilityEngine`)?
- **Business Logic Isolation**: Return/exchange calculations involve strict date math (30-day window from `delivered_at`), category hygiene rules, and final sale restrictions.
- **Zero-LLM Decision Making**: The LLM is **never** permitted to calculate eligibility. Python decides; the LLM explains.

### 3.4 Why Tool Calling Architecture?
- Decouples LLM intent understanding from data access and business actions.
- Tools enforce strict Pydantic input schemas and return structured `ToolResult` objects.

---

## 4. Architectural Trade-offs

| Architectural Dimension | Chosen Approach | Advantages (Pros) | Trade-offs / Disadvantages (Cons) |
| :--- | :--- | :--- | :--- |
| **Session Persistence** | In-Memory `SessionManager` + `localStorage` | Zero database overhead; ultra-fast local state lookup. | Not distributed across multi-instance server deployments; resets on container restart. |
| **Vector Database** | Qdrant Cloud Cluster | High-performance HNSW vector retrieval; cloud hosted. | Requires external network connectivity to Qdrant cluster endpoint. |
| **Agent Planning** | LLM Structured JSON Planning | Highly flexible intent classification across diverse user phrasing. | Requires strict schema validation and fallback heuristic planner on API timeout. |

---

## 5. Guardrails and Safety

- **Data Privacy Guardrail**: Prevents exposing order data belonging to other customer IDs.
- **Discount Waiver Guardrail**: Automatically blocks custom discount or price waiver requests ("I cannot authorize custom discounts.").
- **Prompt Injection Defense**: Prevents malicious users from overriding system instructions.
- **Ungrounded Policy Refusal**: Returns polite refusal when queried about non-existent policies (e.g. "VIP lifetime membership").

---

## 6. Known Limitations

1. **Storage Non-Persistence**: Session history is stored in-memory (production requires Redis / PostgreSQL).
2. **Fixed Benchmark Dataset**: Evaluated against the fixed 10-order dataset (`data/orders.json`).
3. **Simulated CRM Integration**: Escalation creates mock tickets (`SUP-XXXX`) rather than pushing directly to Zendesk / Salesforce API.
4. **Unauthenticated REST API**: API endpoints do not require customer JWT authentication tokens.

---

## 7. Operational Discovery Questions for Trendly Team

To prepare this system for enterprise production deployment, we recommend aligning on the following five operational questions with the Trendly customer operations team:

1. **Escalation Workflow & Ownership**: *What types of customer issues should always be escalated to a human agent, and how should those escalations be routed (team, priority, SLA)?*

2. **Return & Exchange Exception Handling**: *Are there cases where Trendly allows exceptions to return/exchange policies, and who has the authority to approve those exceptions?*
3. **Customer Verification Requirements**: *What verification steps should be required before the AI can reveal order details or perform actions such as returns and exchanges?*
4. **Policy Ownership & Updates**: *Who owns maintaining customer support policies, and how frequently do shipping, refund, return, or exchange rules change?*
5. **Success Metrics & Business Goals**: *How should Trendly measure the success of this AI support assistant (for example: ticket deflection, first-contact resolution, CSAT, escalation rate, or response time)?*
