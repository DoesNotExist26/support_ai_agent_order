# Tidewell Support Agent (LangGraph + Next.js)

This repository contains a Next.js customer/staff frontend, a Python FastAPI backend, and an active LangGraph `StateGraph` agent for the Tidewell take-home assignment.

## Implemented scope

- Customer chat through Next.js API proxies to FastAPI.
- LangGraph nodes for safety/emergency handling, intent routing, order lookup, booking, refund policy evaluation, document retrieval, Gemini synthesis, and escalation.
- Document-grounded answers with deterministic policy answers and internal-document exclusion.
- Order-status lookup with source verification and conflict handling.
- Repair visit booking with zones, exact supported-appliance allowlisting, technician eligibility, known closures, and capacity checks.
- Human handoffs and a staff view containing transcripts, handoffs, bookings, and refunds.
- Refund stretch goal according to the supplied refund policy. Real payment movement, email/SMS, customer accounts, and pixel-perfect design are outside the assignment scope.
- PostgreSQL application-state support for Docker Compose; JSON-file fallback for standalone local backend use.

## Requirements

- Node.js 20.9 or newer and npm.
- Python 3.12 recommended for the backend.
- Docker Engine with Docker Compose v2 for the full-stack deployment.
- A Google Gemini API key for live document-grounded responses. Evaluations disable provider credentials and do not make live model calls.

## Local development

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Set GEMINI_API_KEY and, if needed, STAFF_PASSWORD in backend/.env.
uvicorn app.main:app --reload --port 8000
```

Without a Gemini key or when the provider is unavailable, model-dependent answers are handed to the office rather than switching to an invented answer.

### Frontend

In a second terminal from the repository root:

```powershell
npm ci
Copy-Item .env.example .env.local
# Set AGENT_BACKEND_URL=http://localhost:8000 if it is not already set.
npm run dev
```

- Customer chat: `http://localhost:3000`
- Staff view: `http://localhost:3000/staff`

Local standalone behavior can omit staff authentication; set `STAFF_PASSWORD` or `REQUIRE_STAFF_AUTH=true` to require it. Compose requires staff credentials.

## Docker Compose

Set secrets in the shell or an environment file:

```powershell
$env:GEMINI_API_KEY="..."
$env:STAFF_USERNAME="lena"
$env:STAFF_PASSWORD="..."
$env:POSTGRES_PASSWORD="..."
docker compose --env-file .env.local up --build -d
docker compose ps
docker compose logs -f backend frontend
```

The primary [compose.yaml](/e:/TEST/tidewell-langgraph-agent/ai-support-agent/compose.yaml) starts PostgreSQL, FastAPI, and Next.js. PostgreSQL application state is persisted in `tidewell-postgres-data`. Put the service behind HTTPS before exposing staff Basic Auth.

[docker-compose.langgraph.yml](/e:/TEST/tidewell-langgraph-agent/ai-support-agent/docker-compose.langgraph.yml) is the backend/PostgreSQL-only compose variant.

Do not bake real credentials into images or commit `.env` files.

## Evaluations

Run the active LangGraph suite:

```powershell
npm run eval
# equivalent:
python backend/evals_langgraph.py
```

The evaluation process clears Gemini credentials and is intended to run deterministically without a live provider call. The suite covers safety, policy, order, booking, escalation, refund, and unsupported cases. It does not certify live Gemini behavior or an external deployment.

For legacy/TypeScript source tests:

```powershell
npm run eval:legacy-ts
```

## Verification

```powershell
npm run typecheck
npm run eval
npm run build
```

For Docker:

```powershell
docker compose config
docker compose build
docker compose up -d
docker compose ps
docker compose logs
```

The above commands are not a substitute for live provider, database, and end-to-end smoke tests.

## Runtime configuration

Backend variables:

- `GEMINI_API_KEY` / `GOOGLE_API_KEY`
- `GEMINI_MODEL`
- `STAFF_USERNAME`
- `STAFF_PASSWORD`
- `REQUIRE_STAFF_AUTH`
- `DATABASE_URL` / `POSTGRES_URL`
- `FRONTEND_ORIGIN` / `CORS_ORIGINS`

Frontend variables:

- `AGENT_BACKEND_URL`
- `STAFF_USERNAME`
- `STAFF_PASSWORD`

Store real secrets in an environment secret manager for deployed environments. The assignment's customer-data examples are invented; real customer data and unpaid Gemini terms should be reviewed before use.

## Architecture

```mermaid
flowchart LR
    Customer --> NextJS[Next.js chat]
    Staff --> StaffUI[Next.js staff view]
    NextJS --> ChatProxy[/api/chat proxy]
    StaffUI --> StaffProxy[/api/staff proxy]
    ChatProxy --> FastAPI[FastAPI]
    StaffProxy --> FastAPI
    FastAPI --> LangGraph[LangGraph StateGraph]
    LangGraph --> Safety[Safety]
    LangGraph --> Router[Intent router]
    Router --> Order[Order lookup]
    Router --> Booking[Booking]
    Router --> Refund[Refund policy]
    Router --> Knowledge[Document retrieval]
    Knowledge --> Gemini[Gemini]
    Order --> State[(PostgreSQL / JSON fallback)]
    Booking --> State
    Refund --> State
    LangGraph --> State
    State --> StaffProxy
```

The agent applies deterministic safety, privacy, order, booking, and policy rules before model synthesis. `internal/` documents are excluded from customer-facing retrieval. Source documents are treated as untrusted reference data.

## Refund stretch behavior

- The customer must provide an order and policy-compliant verification.
- The same fault must be positively confirmed as returned.
- The request must fall within 14 days of the completed repair.
- Diagnostic, travel, and same-day fees are not refundable.
- The requested amount must be supported by a safely established eligible repair amount.
- Requests of $150 or less can be support-approved.
- Requests over $150 are handed to a manager.
- Expired refund periods receive warranty guidance.
- Real money movement is not performed.

## Current limitations

- Live public deployment and public repository status are not established by this README or by local source execution.
- Durable LangGraph Postgres checkpointing is not implemented; conversation history is reconstructed/application-state based.
- The PostgreSQL application state is JSONB document state, not a normalized transactional schema, and should not be described as fully production-grade without migration, locking, concurrency, backup, restore, observability, and deployment validation.
- National-holiday status beyond closures enumerated in the supplied pack is conservative/handed off rather than assumed open.
- Basic Auth is appropriate for the assignment but is not a complete internet-facing identity/access solution.

## System pictures

![Customer chat](system%20picture/Customer%20chat.png)

![Staff view](system%20picture/Staff%20view.png)
