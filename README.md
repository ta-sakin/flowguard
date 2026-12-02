# FlowGuard — Durable Agentic Workflow & MCP Orchestration Engine

Multi-tenant B2B platform for executing fault-tolerant, stateful AI agent pipelines with **Model Context Protocol (MCP)** tool servers, **Redis/ARQ** async workers, **PostgreSQL** step checkpointing, **Human-in-the-Loop (HITL)** approval gates, **OpenTelemetry** cost/latency tracing, and automated **LLM-as-a-Judge** CI/CD evals.

## Architecture

```
Next.js Dashboard (SSE Live Stream & HITL Approval UI)
        │
        ▼
FastAPI Gateway (Multi-Tenant Auth, Schema Validation, OpenTelemetry)
        │
        ▼
Redis + ARQ Durable Worker Queue (Retries, Rate-Limit Backoff, Checkpointing)
        │
        ├──► PydanticAI Orchestrator (Multi-Model Routing & Fallback)
        │         └──► MCP Tool Server (Company Enrichment, Web Search, DB Lookup)
        └──► PostgreSQL (Workflow Runs, Step Checkpoints, Token/Cost Telemetry)
```

## Quick Start (Local Docker)

```bash
cp .env.example .env
# Add your OPENAI_API_KEY / GEMINI_API_KEY in .env
docker compose up --build
```

- **Frontend Dashboard:** http://localhost:3000
- **FastAPI Docs:** http://localhost:8000/docs
- **MCP Tool Server:** http://localhost:8001/sse

## Publish to Your GitHub (`github.com/ta-sakin`)

Run the included helper script (requires GitHub CLI `gh` authenticated):

```bash
chmod +x publish_to_github.sh
./publish_to_github.sh
```
