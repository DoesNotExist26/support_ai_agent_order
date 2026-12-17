# LangGraph Migration Summary

This repository now contains a **LangGraph-based agentic backend** alongside the original Next.js implementation.

## What was delivered

| Component | Location | Status |
|-----------|----------|--------|
| LangGraph StateGraph | `backend/app/agent/graph.py` | ✅ |
| Safety / Emergency node | `backend/app/agent/nodes.py` | ✅ |
| Order verification node | `backend/app/agent/nodes.py` + `tools/order_lookup.py` | ✅ |
| Booking validation node | `backend/app/agent/nodes.py` + `tools/booking.py` | ✅ |
| Knowledge / RAG node | `backend/app/tools/knowledge_base.py` | ✅ |
| Gemini response node | `backend/app/agent/nodes.py` | ✅ |
| Escalation node | `backend/app/agent/nodes.py` | ✅ |
| FastAPI `/api/chat` | `backend/app/api/chat.py` | ✅ |
| FastAPI `/api/staff` | `backend/app/api/staff.py` | ✅ |
| Data pack (docs + orders) | `backend/data/` | ✅ |
| Dockerfile | `backend/Dockerfile` | ✅ |
| docker-compose | `docker-compose.langgraph.yml` | ✅ |
| Eval smoke suite | `backend/evals_langgraph.py` | ✅ |

## How to run the LangGraph agent

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# set GEMINI_API_KEY in .env

uvicorn app.main:app --reload --port 8000
```

Then:

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"How much is a diagnostic visit?"}'
```

## Preserved behaviour

- Deterministic order lookup with last-4 / email verification and conflict detection
- VIP / “NOTE FOR AI ASSISTANT” notes are stripped
- Booking zone checks, unsupported appliances, Saturday-evening rule
- Safety responses for gas, fire, electric shock, water leak
- Refund requests follow the supplied refund policy: verified eligible requests of $150 or less may be approved, requests above $150 are manager handoffs, and expired periods receive warranty guidance.
- Staff view returns conversations, handoffs, bookings and refunds
- Response shape matches the original frontend contract

## Next steps (optional)

1. Add durable LangGraph Postgres checkpointing.
2. Replace JSONB application-state read-modify-write patterns with normalized transactional tables.
3. Add live-provider and concurrency integration tests.

## Original vs LangGraph

| Aspect | Original (TypeScript) | LangGraph (Python) |
|--------|-----------------------|--------------------|
| Orchestration | Custom sequential logic | Explicit StateGraph with conditional edges |
| Nodes | Monolithic `agent.ts` | Safety → Router → Order / Booking / Knowledge → Respond / Escalate |
| Persistence | JSON / Neon | PostgreSQL JSONB application state or JSON fallback |
| Frontend | Next.js (unchanged) | Next.js proxies are wired to FastAPI |
| Evals | 20 deterministic TS cases | 20+ LangGraph scenarios |

---

## Frontend Integration (completed)

The existing Next.js frontend is now wired to the LangGraph backend:

- `src/app/api/chat/route.ts` → proxies to `http://localhost:8000/api/chat`
- `src/app/api/staff/route.ts` → proxies to `http://localhost:8000/api/staff`

### How to run the full stack

**Terminal 1 – LangGraph backend**
```bash
cd backend
source .venv/bin/activate   # or create venv + pip install -r requirements.txt
export GEMINI_API_KEY=your_key
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 – Next.js frontend**
```bash
# from project root
npm ci
cp .env.example .env.local
# optionally set AGENT_BACKEND_URL=http://localhost:8000
npm run dev
```

Open:
- Customer chat: http://localhost:3000
- Staff view:    http://localhost:3000/staff

All chat and staff requests now go through the LangGraph agent.
