# GCC Control Tower — Architecture

> **Illustrative data · Pilot** — All architecture reflects the v1 production-ready pilot.
> Replace mock/seed data with live source-system integrations in v2.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Frontend Architecture](#3-frontend-architecture)
4. [Backend Architecture](#4-backend-architecture)
5. [Data Platform Architecture](#5-data-platform-architecture)
6. [Database Schema](#6-database-schema)
7. [Authentication & Security](#7-authentication--security)
8. [Caching Strategy](#8-caching-strategy)
9. [AI Chat Architecture](#9-ai-chat-architecture)
10. [Deployment Architecture](#10-deployment-architecture)
11. [Monitoring & Observability](#11-monitoring--observability)
12. [Data Flow Diagrams](#12-data-flow-diagrams)

---

## 1. System Overview

The **GCC Control Tower** is a command-and-control dashboard for Google's Global Capability Centre (GCC) in India. It provides real-time visibility across 8 functional teams (847 headcount) during the monthly financial close cycle and ongoing operations.

### Core Capabilities

| Capability | Description |
|---|---|
| **GCC Value & Scale** | Headcount trends, function breakdown, open roles, attrition |
| **Finance Control Tower** | Month-end close progress, reconciliation exceptions, risk tracking |
| **Data Platform Health** | Pipeline freshness, SLA monitoring, failure alerting |
| **Ask AI** | GPT-4o-mini powered Q&A grounded in live GCC data |

### Design Principles

- **Trust by design** — Every metric carries source, owner, certified status, and timestamp
- **Role-based data isolation** — Function heads see only their own data
- **Mock-first pilot** — All data seeded and labelled "Illustrative data · Pilot"
- **API-first** — Frontend is fully decoupled; any client can consume the API
- **Cache aggressively** — 5-min Redis TTL on all GET endpoints; zero DB hits per cached request

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                                  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Next.js 14 (App Router) · TypeScript · Tailwind CSS         │   │
│  │  TanStack Query · Recharts · Deployed on port 3000           │   │
│  └──────────────────────────────────────────────────────────────┘   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTPS / REST (JSON)
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        API LAYER                                     │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  FastAPI · Python 3.12 · Pydantic v2 · SQLAlchemy 2 async   │   │
│  │  JWT (HS256) · RBAC · Port 8000                              │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                │                     │                               │
│         ┌──────▼──────┐       ┌──────▼──────┐                       │
│         │  Redis 7    │       │ OpenAI API  │                       │
│         │  Cache      │       │ GPT-4o-mini │                       │
│         │  port 6379  │       │ (optional)  │                       │
│         └─────────────┘       └─────────────┘                       │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ async SQLAlchemy / asyncpg
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                      │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  PostgreSQL 16 · Star schema (public + staging + marts)      │   │
│  │  Port 5432                                                   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                │                                                     │
│         ┌──────▼──────────────────────────┐                         │
│         │  dbt Core 1.8                   │                         │
│         │  Staging models → Mart models   │                         │
│         └──────────────────────────────────┘                        │
│                │                                                     │
│         ┌──────▼──────────────────────────┐                         │
│         │  Dagster 1.9                    │                         │
│         │  Daily 06:00 IST pipeline       │                         │
│         │  Port 3001 (Dagster UI)         │                         │
│         └──────────────────────────────────┘                        │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. Frontend Architecture

### Directory Structure

```
apps/web/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── layout.tsx          # Root layout (Inter font, metadata)
│   │   ├── page.tsx            # Login page
│   │   └── dashboard/
│   │       ├── layout.tsx      # Dashboard shell (sidebar + topbar)
│   │       ├── page.tsx        # Overview / home view
│   │       ├── value-scale/    # GCC Value & Scale view
│   │       ├── finance/        # Finance Control Tower view
│   │       ├── data-health/    # Data Platform Health view
│   │       └── ask-ai/         # AI Chat view
│   ├── components/
│   │   ├── dashboard/          # Feature components
│   │   │   ├── KPICard.tsx     # Metric tile with trust indicator
│   │   │   ├── CloseTracker.tsx # Gantt-style close pipeline
│   │   │   ├── ReconciliationTable.tsx
│   │   │   ├── PipelineGrid.tsx
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── EarlyWarnings.tsx
│   │   │   └── SparklineChart.tsx
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx     # Collapsible dark sidebar
│   │   │   └── TopBar.tsx      # Header with export
│   │   └── ui/                 # Primitives (Button, Card, Badge)
│   ├── lib/
│   │   ├── types.ts            # All TypeScript interfaces
│   │   ├── utils.ts            # Utility functions
│   │   └── mock-data.ts        # Pilot seed data (mirrors DB)
│   └── styles/
│       └── globals.css         # Tailwind base + custom scrollbar
├── package.json
├── tailwind.config.ts
└── tsconfig.json               # strict: true
```

### State Management

| Concern | Solution |
|---|---|
| Server state / API data | TanStack Query (react-query) |
| Auth state | `localStorage` (pilot) → NextAuth v5 (production) |
| UI state (sidebar, modals) | React `useState` + `useReducer` |
| Form state | React `useForm` (uncontrolled) |

### Key Design Decisions

- **No Redux** — TanStack Query handles all async/server state; local `useState` for UI
- **Mock data layer** — `src/lib/mock-data.ts` mirrors the DB exactly; swap with TanStack Query `queryFn` calls to go live
- **Strict TypeScript** — All interfaces in `types.ts`; zero `any` allowed
- **Trust indicators** — Every `KPICard` shows `source`, `owner`, `certified`, `last_updated`

---

## 4. Backend Architecture

### API Router Map

```
FastAPI app (main.py)
│
├── GET  /health                    — Liveness probe
├── GET  /health/detailed           — Readiness probe (DB + Redis)
│
├── POST /auth/token                — JWT issuance (OAuth2 form)
├── GET  /auth/me                   — Current user info
│
├── GET  /metrics/                  — All KPI tiles (Redis-cached 5m)
├── GET  /metrics/{code}            — Single metric
│
├── GET  /close/stages              — Close stage list
├── GET  /close/tasks               — Tasks (filtered by stage/function)
├── GET  /close/overview            — Aggregated close summary
│
├── GET  /recon/exceptions          — Exceptions (RBAC: fn_head filtered)
├── GET  /recon/summary             — Aggregated exception stats
│
├── GET  /pipelines/                — All pipelines
├── GET  /pipelines/summary         — Health stats
│
├── GET  /workforce/summary         — Function headcount (RBAC filtered)
├── GET  /workforce/totals          — Cross-function totals
│
├── POST /ai/chat                   — AI Q&A (OpenAI or mock)
├── GET  /ai/suggested-questions    — Role-personalised suggestions
│
└── GET  /export/brief              — Markdown executive brief
```

### Service Layer

```
app/
├── core/
│   ├── config.py       # Pydantic Settings (env vars)
│   ├── database.py     # Async SQLAlchemy engine + session factory
│   ├── security.py     # JWT encode/decode, password hashing
│   └── cache.py        # aioredis client, get_cache() dependency
├── models/             # SQLAlchemy ORM models (10 tables)
├── routers/            # FastAPI routers (1 file per domain)
└── services/
    ├── ai_service.py   # AI orchestration (OpenAI + mock fallback)
    ├── metric_service.py # Metric fetch + Redis cache-aside
    └── seed_service.py # DB seed (async, idempotent)
```

### Dependency Injection Pattern

```python
# Every endpoint that needs DB + cache:
@router.get("/metrics/")
async def get_metrics(
    db: AsyncSession = Depends(get_db),         # SQLAlchemy session
    cache = Depends(get_cache),                  # Redis client (or None)
    current_user: User = Depends(get_current_user),  # JWT auth
):
    ...
```

---

## 5. Data Platform Architecture

### Pipeline Flow

```
Source Systems                  Dagster (06:00 IST daily)
──────────────                  ─────────────────────────
Workday HCM    ─────────────►  raw_workday_headcount
SAP S/4 HANA   ─────────────►  raw_sap_journal_entries   ──► dbt_staging_models
Recon Engine   ─────────────►  raw_recon_exceptions               │
                                                                   ▼
                                                          dbt_mart_models
                                                                   │
                                                                   ▼
                                                          pipeline_health_check
                                                                   │
                                                                   ▼
                                                          FastAPI serves marts
                                                          (queried by dashboard)
```

### dbt Model Layers

```
PostgreSQL: public schema (raw tables — seeded / source-system ingested)
     │
     ▼ dbt run --select staging.*
PostgreSQL: staging schema
     ├── stg_headcount         (clean + vacancy_rate)
     ├── stg_close_tasks       (tasks + stage joined)
     ├── stg_reconciliation    (exceptions + sla_bucket + materiality)
     └── stg_pipelines         (health_level + sla_breached flag)
     │
     ▼ dbt run --select marts.*
PostgreSQL: marts schema
     ├── dim_function          (functions + head + current HC)
     ├── dim_metric            (KPIs + trust metadata)
     ├── fact_close_stage      (stages + task-level rollups)
     ├── fact_headcount_daily  (HC with MoM + YoY deltas)
     └── fact_reconciliation   (exceptions + risk scores)
```

---

## 6. Database Schema

### Entity Relationship Diagram

```
users ──────────────────────────────────────────────┐
  id (PK)                                           │
  email (UNIQUE)                                    │
  full_name                                         │
  hashed_password                                   │
  role: gcc_leader | function_head |                │
        hq_stakeholder | admin                      │
  function_id (FK → gcc_functions)  ◄───────────┐  │
  is_active                                      │  │
                                                 │  │
gcc_functions ─────────────────────────────────► │  │
  id (PK)                                        │  │
  code (UNIQUE)                                  │  │
  name                                           │  │
  head_user_id (FK → users) ─────────────────────┘  │
  cost_center                                        │
                                                     │
headcount_snapshots ──────────────────────────────► │
  id (PK)                                            │
  function_id (FK)                                   │
  snapshot_date (UNIQUE per function)                │
  headcount / open_roles / attrition_ytd             │
                                                     │
close_stages                                         │
  id (PK)                                            │
  period ("2026-11")                                 │
  name / display_order                               │
  planned_start|end / actual_start|end               │
  completion_pct / status / at_risk_count            │
     │                                               │
close_tasks ───────────────────────────────────────►│
  id (PK)                                            │
  stage_id (FK → close_stages)                       │
  function_id (FK → gcc_functions)                   │
  name / owner / due_date                            │
  status / is_at_risk / blocker_note                 │
                                                     │
reconciliation_exceptions                            │
  id (PK)                                            │
  function_id (FK) ──────────────────────────────► │
  period / account_code / account_name              │
  variance_amount / aging_days                      │
  status: open|in_progress|resolved|escalated       │
                                                    │
data_pipelines                                      │
  id (PK)                                           │
  code (UNIQUE)                                     │
  function_id (FK) ──────────────────────────────►│
  status: fresh|stale|failed|running               │
  last_run_at / last_success_at / sla_hours        │
                                                   │
metrics                                            │
  id (PK)                                          │
  code (UNIQUE)                                    │
  current_value / previous_value / target_value    │
  sparkline_data (JSONB)                           │
  source_system / data_owner / certified           │
                                                   │
early_warnings                                     │
  id (PK) / code (UNIQUE)                          │
  title / message / severity                       │
  function_id (FK) / is_active                     │
                                                   │
audit_logs                                         │
  id (PK)                                          │
  user_id (FK → users)                             │
  action / resource_type / resource_id             │
  details (JSONB) / ip_address / created_at        │
```

### Key Indexes

| Table | Index | Purpose |
|---|---|---|
| `users` | `email` | Login lookup |
| `headcount_snapshots` | `(function_id, snapshot_date)` | Range queries |
| `close_tasks` | `stage_id`, `function_id` | Filter by stage/function |
| `reconciliation_exceptions` | `(function_id, period)`, `status` | RBAC filter + status |
| `audit_logs` | `user_id`, `action`, `created_at` | Audit queries |

---

## 7. Authentication & Security

### Auth Flow

```
Client                     FastAPI                    PostgreSQL
──────                     ───────                    ──────────
POST /auth/token
  username=email
  password=plain
                ──────────►  verify password (bcrypt)
                             query users WHERE email=?  ──► SELECT
                             if match: issue JWT (HS256)  ◄──
                ◄──────────  { access_token, token_type }

GET /metrics/ (Bearer token)
                ──────────►  decode JWT (verify sig+exp)
                             inject User object (Depends)
                             check role for RBAC
                             fetch data (RLS if fn_head)
                ◄──────────  JSON response
```

### Role-Based Access Control (RBAC)

| Role | Access |
|---|---|
| `gcc_leader` | All functions, all data |
| `function_head` | Own function only (enforced in every query) |
| `hq_stakeholder` | Read-only, all functions (no PII) |
| `admin` | All data + seed/admin endpoints |

### Security Headers (FastAPI Middleware)

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Strict-Transport-Security: max-age=31536000`
- CORS: restricted to `ALLOWED_ORIGINS` env var

### JWT Configuration

| Setting | Value |
|---|---|
| Algorithm | HS256 |
| Expiry | 480 min (8 hours) default |
| Secret | `SECRET_KEY` env var (min 32 chars) |
| Rotation | Manual (OIDC plug-in planned for v2) |

---

## 8. Caching Strategy

### Redis Cache-Aside Pattern

```
Client Request
      │
      ▼
  GET /metrics/
      │
      ▼
 ┌─────────────────────────────────┐
 │  cache_key = "metrics:all:all"  │
 │  cached = redis.get(cache_key)  │
 │                                 │
 │  if cached → return JSON        │  ← cache HIT (p50: <5ms)
 │                                 │
 │  else:                          │
 │    rows = db.fetch(Metric)      │  ← cache MISS: DB query
 │    redis.setex(key, 300, json)  │  ← set 5-min TTL
 │    return rows                  │
 └─────────────────────────────────┘
```

### Cache Key Schema

| Endpoint | Cache Key Pattern | TTL |
|---|---|---|
| `GET /metrics/` | `metrics:all:all` | 300s |
| `GET /metrics/?category=X` | `metrics:X:all` | 300s |
| `GET /close/overview` | `close:overview:2026-11` | 300s |
| `GET /pipelines/summary` | `pipelines:summary` | 60s |
| `GET /recon/summary` | `recon:summary:2026-11` | 300s |

> **Cache invalidation:** On seed re-run, `FLUSHDB` is called on Redis.
> In production, targeted `DEL` calls per resource type.

---

## 9. AI Chat Architecture

### Request Flow

```
User types question
        │
        ▼
  POST /ai/chat
  { message, history[] }
        │
        ▼
  ai_service.chat()
        │
   ┌────▼────────────────────────────────────┐
   │  OPENAI_API_KEY set?                    │
   │                                         │
   │  YES → OpenAI GPT-4o-mini              │
   │        system prompt: GCC context       │
   │        last 3 turns of history          │
   │        temperature: 0.2 (factual)       │
   │        max_tokens: 800                  │
   │                                         │
   │  NO  → Mock responses                  │
   │        keyword pattern matching         │
   │        5 pre-built CFO-ready answers    │
   └────────────────────────────────────────┘
        │
        ▼
  Extract citations ([Source] regex)
        │
        ▼
  Return: { answer, citations[], confidence, model_used, latency_ms }
        │
        ▼
  Frontend: render markdown + evidence panel
```

### System Prompt Design

The AI is grounded with:
- Current headcount by function (8 functions, 847 total)
- November 2026 close status (7 stages, % complete)
- Pipeline health (12 pipelines, 3 unhealthy)
- Recon exceptions summary (18 open, ~$1.4M)
- Rules: cite sources, label as Illustrative, never invent

---

## 10. Deployment Architecture

### Docker Compose Services

```
docker-compose.yml
│
├── postgres   (image: postgres:16-alpine, port 5432)
│              healthcheck: pg_isready
│              volume: postgres_data
│
├── redis      (image: redis:7-alpine, port 6379)
│              healthcheck: redis-cli ping
│              volume: redis_data
│
├── api        (build: infra/docker/api.Dockerfile)
│              port 8000
│              depends_on: postgres (healthy), redis (healthy)
│              env: DATABASE_URL, REDIS_URL, SECRET_KEY
│
├── web        (build: infra/docker/web.Dockerfile)
│              port 3000
│              depends_on: api
│              env: NEXT_PUBLIC_API_URL
│
└── dagster    (build: infra/docker/dagster.Dockerfile)
               port 3001 (Dagster UI)
               depends_on: postgres (healthy)
               env: DATABASE_URL, DAGSTER_HOME
```

### Production Considerations (v2)

| Concern | Recommendation |
|---|---|
| **Secrets** | Google Secret Manager / AWS Secrets Manager |
| **Database** | Cloud SQL (GCP) or RDS (AWS) with read replicas |
| **Redis** | Memorystore (GCP) or ElastiCache (AWS) |
| **TLS** | Load balancer termination (not in containers) |
| **Auth** | Google OIDC / Okta via OIDC plug-in |
| **Monitoring** | Cloud Monitoring + Grafana |
| **CI/CD** | GitHub Actions → Cloud Build → Cloud Run |

---

## 11. Monitoring & Observability

### Health Endpoints

```
GET /health
→ { status: "healthy", timestamp, version }

GET /health/detailed
→ {
    status: "healthy",
    checks: {
      database: { status: "ok", latency_ms: 12 },
      redis:    { status: "ok", latency_ms: 2 },
      api:      { status: "ok" }
    }
  }
```

### Structured Logging

All API logs are JSON structured with:
- `request_id` (UUID per request, in `X-Request-ID` header)
- `user_id` (from JWT, anonymised in prod)
- `method`, `path`, `status_code`, `latency_ms`
- `environment` (`dev` / `prod`)

### Key Metrics to Monitor (Prometheus / Cloud Monitoring)

| Metric | Alert Threshold |
|---|---|
| `http_request_duration_p95` | > 500ms |
| `http_error_rate` | > 1% |
| `redis_cache_hit_rate` | < 70% |
| `pipeline_health_pct` | < 80% |
| `recon_exceptions_aging_30d` | > 0 |

---

## 12. Data Flow Diagrams

### Close Period Data Flow

```
Day 1 of close month
        │
        ▼
Dagster: 06:00 IST daily run
  → raw_sap_journal_entries  (SAP S/4 OData API)
  → dbt: stg_close_tasks     (clean + derive is_overdue)
  → dbt: fact_close_stage    (aggregate per stage)
        │
        ▼
FastAPI: GET /close/overview
  → query fact_close_stage (or raw close_stages in pilot)
  → Redis cache (5 min TTL)
        │
        ▼
Frontend: CloseTracker component
  → Gantt-style bar per stage
  → Red/amber/green by completion_band
  → at_risk_count badges
  → Click → drill into tasks (GET /close/tasks?stage_id=X)
```

### Reconciliation Exception Flow

```
Recon engine runs (nightly)
        │
        ▼
Writes to reconciliation_exceptions (via API or direct DB write)
        │
        ▼
Dagster: raw_recon_exceptions asset validates row count
  → dbt: stg_reconciliation (sla_bucket, materiality_tier)
  → dbt: fact_reconciliation (risk_score per exception)
        │
        ▼
FastAPI: GET /recon/exceptions
  RBAC check: function_head → WHERE function_id = user.function_id
  gcc_leader  → no filter (all 23 exceptions)
        │
        ▼
Frontend: ReconciliationTable
  → Sortable by aging, variance, status
  → Red badges for escalated, aging > 30d
  → Export via GET /export/brief includes top 5 exceptions
```

---

*Document version: 1.0.0 — GCC Control Tower Pilot*
*Last updated: November 2026*
*Owner: GCC Data Engineering Team*
