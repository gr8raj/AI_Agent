# TalentOps AI

Enterprise Agentic Intelligence for recruitment operations. A portfolio-ready starter built around multi-agent orchestration, RAG, guarded analytics tools, caching, and observability.

> **Safety by design:** demo mode uses synthetic data. The analytics tool is read-only. Never upload real candidate PII to a demo or third-party LLM without your organisation's approval and appropriate data-processing controls.

## What it demonstrates
- FastAPI backend with a provider-neutral LLM adapter (demo mode works without an API key).
- LangGraph-ready agent workflow: router, knowledge retrieval, analytics, answer synthesis.
- RAG ingestion/retrieval interfaces with Qdrant integration points.
- Pydantic request/response validation and basic prompt/output guardrails.
- Redis response cache with graceful in-memory fallback.
- Structured execution traces, OpenTelemetry hooks, health endpoint, and Prometheus metrics endpoint.
- React + TypeScript operations console.
- Docker Compose for API, Redis, Qdrant, and the frontend.

## Quick start (demo mode)

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Frontend: http://localhost:5173
- Health: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics

Demo mode does not require an LLM key. The assistant returns a deterministic synthetic-data answer so the whole workflow can be explored safely.

## Enable an LLM
Set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` in `.env`. The starter uses the OpenAI Python SDK. Keep secrets in environment variables or a secret manager; never commit `.env`.

## Suggested build milestones
1. Run the demo and inspect the API + UI.
2. Add Entra ID authentication and role/tenant authorization before connecting real enterprise data.
3. Implement document ingestion, chunking, metadata filters, and Qdrant persistence.
4. Add approved, parameterized SQL analytics tools with row-level security.
5. Add LangGraph persistence, human approval for write actions, and richer evaluation datasets.
6. Deploy behind an enterprise gateway with managed secrets, network isolation, audit retention, and alerting.

## Architecture

```mermaid
flowchart TD
  U[Recruitment user] --> UI[React operations console]
  UI --> API[FastAPI API + auth boundary]
  API --> G[Input guardrails]
  G --> R[Agent router]
  R --> K[Knowledge agent / RAG]
  R --> A[Recruitment analytics agent]
  K --> Q[(Qdrant vector store)]
  K --> D[(Approved policy documents)]
  A --> S[(SQL Server read-only views)]
  K --> O[Answer synthesis]
  A --> O
  O --> V[Output validation + citations]
  V --> API
  API <--> C[(Redis cache)]
  API --> T[OpenTelemetry / Langfuse traces]
  T --> M[Prometheus / Grafana]
```

## Important production notes
This repository is a starter, not a production-certified HR system. Before production use, implement SSO, authorization at every tool/data boundary, tenant isolation, PII minimization/redaction, retention policies, prompt-injection testing, retrieval access filters, model evaluation, rate limits, and security review. The demo analytics tool must not be pointed at a live HR database.
