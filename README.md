# Trendly Agentic AI Customer Support Assistant

An enterprise-grade Agentic AI Customer Support Assistant for **Trendly Fashion E-commerce**, designed for high-precision multi-turn support, order tracking, deterministic return/exchange processing, policy query answering via Retrieval Augmented Generation (RAG), and automated human support escalation.

---

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Component Responsibilities](#component-responsibilities)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Environment Variables](#environment-variables)
- [Running Locally](#running-locally)
- [API Endpoints](#api-endpoints)
- [Frontend Usage](#frontend-usage)
- [Testing](#testing)
- [AI Usage Disclosure](#ai-usage-disclosure)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)

---

## Overview

The **Trendly AI Support Assistant** is a production-quality, tool-calling agentic AI application built to automate customer support workflows for an e-commerce fashion retailer.

Unlike basic chat completion wrappers or keyword-matching scripts, Trendly uses **dynamic LLM tool calling via LangGraph StateGraph** to orchestrate actions:
- **Order Lookup & Status Explanation**: Real-time tracking of orders (`TR-XXXX`) loaded from the repository.
- **Policy Grounding (RAG)**: Answering customer policy questions strictly using Qdrant vector retrieval over `trendly_policy.md`.
- **Deterministic Return & Size Exchange Eligibility**: Business logic executed by a zero-LLM Python rules engine (`EligibilityEngine`) to evaluate 30-day windows, hygiene categories, final sale items, missing packaging, and refund channels.
- **Human Support Escalation**: Automatic ticket creation (`SUP-XXXX`) for lost parcels (`TR-4526`) or explicit customer requests to speak with a human.
- **Multi-Turn Conversation Memory**: State persistence maintaining active Order IDs (`current_order_id`) across turns.

---

## Features

- 📦 **Order Status Tracking**: Retrieves live fulfillment, carrier, tracking number, and line item details.
- 📖 **Grounded Policy RAG**: Qdrant vector search using Gemini Embeddings (`gemini-embedding-001`) with zero hallucination.
- ↩ **Return Processing**: Evaluates 30-calendar-day delivery windows, hygiene restrictions, and issue-based shipping fee refunds.
- 🔄 **Size Exchange Engine**: Enforces size-only exchange rules and automatic refund conversion if requested size is out of stock.
- 👤 **Human Agent Escalation**: Generates support tickets (`SUP-XXXX`) with handoff summaries and operating support hours.
- 💬 **Multi-Turn Session Memory**: Retains order context across implicit user queries (e.g. *"Can I return it?"*).
- 🛡️ **Safety & Guardrails**: Blocks custom discount requests, cross-customer data leakage, and prompt extraction attempts.
- 🖥️ **Full-Screen Workspace UI**: Modern HTML5/CSS3/JS interface with past conversations sidebar (`localStorage`) and rich card rendering.

---

## Policy RAG Indexing & Persistent Vector Storage

The system performs **one-time policy embedding generation** to conserve Gemini API quota:

- **Initial Startup / Document Change**:
  1. Loads `data/trendly_policy.md` and calculates its SHA-256 hash.
  2. Chunks the policy text and calls Gemini Embedding API (`gemini-embedding-001`).
  3. Uploads vector points to Qdrant Cloud (`trendly_policy_v1`).
  4. Saves index metadata and document hash to `data/policy_index_metadata.json`.

- **Future Application Startups**:
  1. Detects existing vector index in Qdrant and matches SHA-256 document hash.
  2. **Skips embedding generation completely** (zero Gemini API calls).
  3. Reuses existing Qdrant vectors directly.

- **Forced Re-indexing**:
  - Setting `FORCE_POLICY_REINDEX=true` in `.env` forces the system to clear the existing collection and regenerate embeddings.

---

## Architecture

```text
                               ┌───────────────────────────┐
                               │   Customer / Browser UI   │
                               └─────────────┬─────────────┘
                                             │ HTTP (POST /api/v1/chat)
                                             ▼
                               ┌───────────────────────────┐
                               │   FastAPI Web Application │
                               └─────────────┬─────────────┘
                                             │
                                             ▼
                               ┌───────────────────────────┐
                               │   LangGraph Agent Graph   │
                               └─────────────┬─────────────┘
                                             │
                      ┌──────────────────────┴──────────────────────┐
                      ▼                                             ▼
            ┌───────────────────┐                         ┌───────────────────┐
            │   Planner Node    │                         │  Responder Node   │
            │  (Groq LLM Call)  │                         │ (Groq Grounding)  │
            └─────────┬─────────┘                         └───────────────────┘
                      │ Tool Selection & Arguments
                      ▼
            ┌───────────────────┐
            │   Router Node     │
            └─────────┬─────────┘
                      │ Execute Tools
                      ▼
            ┌───────────────────┐
            │ ToolExecutor Node │
            └─────────┬─────────┘
                      │
   ┌──────────────────┼──────────────────┬──────────────────┬──────────────────┐
   ▼                  ▼                  ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ order_lookup │   │policy_search │   │check_return  │   │check_exchange│   │escalate_human│
└──────┬───────┘   └──────┬───────┘   └──────┬───────┘   └──────┬───────┘   └──────┬───────┘
       │                  │                  │                  │                  │
       ▼                  ▼                  ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌─────────────────────────────────┐   ┌──────────────┐
│Order         │   │Qdrant Vector │   │   Pure Python Business Rules    │   │Escalation    │
│Repository    │   │Database      │   │     (EligibilityEngine)         │   │Service       │
└──────────────┘   └──────────────┘   └─────────────────────────────────┘   └──────────────┘
```

---

## Component Responsibilities

| System Component | Responsibility | Enforcement Policy |
| :--- | :--- | :--- |
| **LLM (Groq `llama-3.3-70b-versatile`)** | Intent classification, slot extraction, tool selection, and natural language synthesis. | LLM plans actions and explains output; **NEVER** makes business eligibility decisions. |
| **LangGraph Agent Graph** | Orchestrates flow across `PlannerNode` -> `RouterNode` -> `ToolExecutorNode` -> `ResponderNode`. | Manages state transitions, tool execution lists, and session persistence. |
| **Deterministic Business Rules Engine** | Evaluates return/exchange eligibility, delivery window limits, packaging fees, and refund methods in pure Python. | **Zero LLM**, zero database calls. Python decides; LLM explains. |
| **Policy RAG Pipeline** | Indexes `trendly_policy.md` using Gemini embeddings into Qdrant Cloud (`trendly_policy_v1`). | Returns exact text chunks for grounded policy answers. |
| **Tool Registry Framework** | Exposes decoupled tools wrapped in strict Pydantic schema validation. | Thread-safe, isolated, and unit-tested. |

---

## Tech Stack

- **Core Backend Framework**: Python 3.12, FastAPI, Pydantic v2, `uv` Package Manager.
- **Agent Orchestration**: LangGraph (`StateGraph`), Groq API (`llama-3.3-70b-versatile`).
- **Retrieval & Embeddings**: Qdrant Cloud Vector DB (`qdrant-client`), Google Gemini Embeddings (`gemini-embedding-001`).
- **Frontend Workspace**: HTML5, Vanilla CSS3, Vanilla JavaScript (ES6+), LocalStorage.
- **Automated Testing**: pytest, pytest-asyncio, FastAPI TestClient.
- **Containerization**: Docker, Docker Compose.

---

## Project Structure

```text
Trendly/
├── Dockerfile                  # Container build definition
├── docker-compose.yml          # Container orchestration service config
├── pyproject.toml              # Project dependencies & tool settings (uv)
├── README.md                   # Complete architectural & operational guide
├── PROMPTS.md                  # Comprehensive prompt engineering audit log
├── SOLUTION.md                 # Technical design rationale & solution note
├── EVALUATION_REPORT.md        # E2E test results & capability matrix report
├── app/
│   ├── main.py                 # FastAPI entrypoint, lifespan, CORS, and static file router
│   ├── core/                   # Configuration (pydantic-settings), logging, exceptions
│   ├── models/                 # Domain Pydantic models (Order, Item, Session)
│   ├── schemas/                # API DTO schemas (Chat, Order, Policy, Return, Exchange, Escalation)
│   ├── repositories/           # Order Data Repository (loads data/orders.json)
│   ├── services/               # Order, Policy RAG, Session, Return, Exchange, Escalation services
│   ├── rag/                    # Loader, Chunker, Gemini Embeddings, Qdrant client
│   ├── rules/                  # Pure Python EligibilityEngine (Business rules)
│   ├── tools/                  # Abstract BaseTool, ToolRegistry & 7 Tool implementations
│   ├── integrations/           # Resilient Groq Client with primary/fallback API key failover
│   ├── agents/                 # LangGraph Agent (State, Planner, Router, Executor, Responder, Prompts)
│   └── api/v1/                 # REST API Controllers (Health, Chat, Policy, Tools)
├── data/
│   ├── orders.json             # Official assignment benchmark dataset (TR-4521 .. TR-4530)
│   └── trendly_policy.md       # Official Trendly customer support policy document
├── frontend/                   # Full-screen workspace UI, CSS design system, JS modules
└── tests/
    ├── E2E_TEST_PLAN.md        # E2E test plan & benchmark specifications
    ├── conftest.py             # Shared pytest fixtures (TestClient)
    ├── unit/                   # Unit test suite for models, tools, rules, RAG, and agents
    ├── integration/            # Agent Graph chat flow integration tests
    └── e2e/                    # 7 End-to-end benchmark test suites (83 passing tests)
```

---

## Setup Instructions

### 1. Prerequisites
- **Python 3.12+**
- **`uv` Package Manager** (or standard `pip` / `venv`)
- **Docker & Docker Compose** (Optional, for containerized run)

### 2. Environment Configuration
Create a `.env` file in the project root (see `.env.example`):

```ini
APP_NAME="Trendly AI Support Assistant"
APP_VERSION="1.0.0"
ENVIRONMENT="development"
LOG_LEVEL="INFO"

# Groq API Keys (Dual Failover)
GROQ_PRIMARY_API_KEY="gsk_..."
GROQ_FALLBACK_API_KEY="gsk_..."
GROQ_MODEL="llama-3.3-70b-versatile"

# Gemini Embeddings Key
GEMINI_API_KEY="AIzaSy..."

# Qdrant Vector DB Configuration
QDRANT_CLUSTER_ENDPOINT="https://eebdcd84-7cf0-4195-8160-4dc88ea6a3ef.sa-east-1-0.aws.cloud.qdrant.io"
QDRANT_API_KEY="eyJhbG..."
QDRANT_COLLECTION_NAME="trendly_policy_v1"
```

---

## Running Locally

### Option A: Local Development Server with `uv`
```bash
# Sync dependencies
uv sync

# Run FastAPI server with Uvicorn
uv run uvicorn app.main:app --reload --port 8000
```
Open **`http://localhost:8000/`** in your browser to launch the Customer Support Workspace.

### Option B: Docker Compose
```bash
# Build and launch application container
docker compose up --build
```
Navigate to **`http://localhost:8000/`**.

---

## API Endpoints

| HTTP Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service health check & version status probe. |
| `POST` | `/api/v1/chat` | Main multi-turn agent chat conversation endpoint. |
| `GET` | `/api/v1/chat/history/{session_id}` | Retrieves session message history & active order context. |
| `DELETE` | `/api/v1/chat/session/{session_id}` | Clears conversation session memory. |
| `GET` | `/api/v1/tools` | Inspects registered agent tools & JSON schemas. |
| `POST` | `/api/v1/policy/search` | Performs raw vector similarity search over Qdrant policy collection. |

### Chat API Request Example (`POST /api/v1/chat`)
```json
{
  "session_id": "sess_12345",
  "message": "Where is my order TR-4521?"
}
```

### Chat API Response Example
```json
{
  "session_id": "sess_12345",
  "message": "Your order TR-4521 is currently in transit via BlueDart (Tracking: BD8871209341). Expected delivery date is July 31, 2026.",
  "tools_used": ["order_lookup"]
}
```

---

## Frontend Usage

The workspace frontend (`frontend/`) provides a full-screen customer chat experience:
- **Past Conversations Sidebar**: Retains recent sessions in `localStorage`, allowing single-click switching between chat threads.
- **Quick Action Pills**: One-click prompt buttons (`Track Order`, `Return Item`, `Size Exchange`, `Return Policy`, `Human Agent`).
- **Rich Card Components**: Renders visual cards for Order Status, Grounded Policy RAG, Return Approvals (`RET-XXXX`), Size Exchanges (`EX-XXXX`), and Escalation Tickets (`SUP-XXXX`).

---

## Testing

Run the full automated test suite (83 unit and E2E tests):
```bash
uv run pytest
```

Output:
```text
================== 83 passed, 2 warnings in 43.10s (0:00:43) ==================
```

---

## AI Usage Disclosure

In accordance with transparent engineering principles, AI tools were utilized during development as follows:

### AI-Assisted Work
- **Initial Boilerplate Generation**: Scaffolding FastAPI routes, Pydantic schemas, and pytest structures.
- **Documentation Drafts**: Assisting in formatting markdown reports and docstrings.
- **Debugging Support**: Analyzing stack traces and test assertions.

### Human-Engineered Core
- **Architectural Topology**: Design of the LangGraph StateGraph nodes, router logic, and session state manager.
- **Business Rules Engine**: Engineering of `EligibilityEngine` in pure Python (100% zero-LLM decision logic).
- **Tool Registry Framework**: Decoupled tool architecture and schema isolation.
- **E2E Evaluation Benchmark**: Design of test scenarios, edge cases, and safety guardrail assertions.

---

## Limitations

1. **Session Storage Non-Persistence**: Session history is stored in-memory in `SessionManager` (resets upon server restart; production requires Redis / PostgreSQL).
2. **Fixed Order Dataset**: The system evaluates against the fixed 10-order benchmark dataset (`data/orders.json`).
3. **Simulated Support Tickets**: Human escalation creates mock ticket IDs (`SUP-XXXX`) rather than pushing directly to Zendesk / Salesforce API.
4. **Unauthenticated Endpoints**: Endpoints do not enforce OAuth2 JWT customer login.

---

## Future Improvements

1. **Redis Session Persistence**: Replace in-memory session manager with Redis JSON for distributed multi-instance deployment.
2. **Real-time WebSockets**: Upgrade HTTP polling/POST chat to WebSockets for streaming token responses.
3. **Live CRM Integration**: Connect human escalation tools directly to Zendesk or Salesforce Service Cloud APIs.
4. **Customer Auth (OAuth2 / OIDC)**: Restrict order lookups to authenticated customer tokens.
