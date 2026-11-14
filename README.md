# GCC Control Tower 🏛️

> **One governed screen. Four views. Full trust.**
> India GCC finance leaders see performance, trust the numbers, and prove value to US headquarters.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)](https://postgresql.org)

---

## 📋 Table of Contents

1. [What is GCC Control Tower?](#what-is-gcc-control-tower)
2. [The Four Views](#the-four-views)
3. [Architecture Overview](#architecture-overview)
4. [⚡ Quick Start (5 minutes)](#-quick-start-5-minutes)
5. [Prerequisites](#prerequisites)
6. [Full Setup Guide](#full-setup-guide)
7. [Environment Variables Reference](#environment-variables-reference)
8. [User Roles & Demo Accounts](#user-roles--demo-accounts)
9. [Working with Mock Data](#working-with-mock-data)
10. [Connecting Real Data Sources](#connecting-real-data-sources)
11. [The AI Analyst (Ask AI)](#the-ai-analyst-ask-ai)
12. [API Reference](#api-reference)
13. [Data Layer (dbt + Dagster)](#data-layer-dbt--dagster)
14. [Testing](#testing)
15. [Deployment](#deployment)
16. [Security](#security)
17. [Troubleshooting](#troubleshooting)
18. [Glossary](#glossary)

---

## What is GCC Control Tower?

A **GCC (Global Capability Centre)** is a company-owned offshore delivery centre — not an outsourcing vendor. India is now home to 1,700+ GCCs employing 1.9 million people. The India GCC finance leader's job is to run a world-class finance operation, prove its value to US headquarters every quarter, and earn more scope and responsibility over time.

**The problem:** Data is fragmented across Workday, Oracle ERP, Jira, Tableau, and spreadsheets. The leader spends days before every HQ meeting collecting numbers that may not agree. Dashboards show figures but not *why* they moved. Month-end close chaos is found too late. HQ doesn't trust the data.

**GCC Control Tower** solves this with four views built around four verbs:

| Verb | View | Question it answers |
|------|------|---------------------|
| **See** | GCC Value & Scale | Are we growing efficiently? |
| **Trust** | Data Platform Health | Can HQ trust these numbers? |
| **Explain** | Finance Control Tower | Is finance running smoothly? |
| **Prove** | Ask AI + Executive Brief | Why should HQ give India more scope? |

---

## The Four Views

### 🔭 1. GCC Value & Scale
**Question:** Are we growing, saving money, and taking on more work?

Key metrics:
- **Total Headcount** (847 / target 900) with 12-month trend by function
- **Attrition Rate** per function — Revenue Accounting at 18.4% flagged
- **Cost per FTE** vs. US equivalent ($18,200 vs $95,000 — $64M+ saved annually)
- **Work Moved from HQ** — 234 processes this year
- **Automation Savings YTD** — $2.34M
- SLA performance table for all 8 functions

*Primary user: GCC Leader (weekly review), HQ Viewer (quarterly)*

---

### 🏦 2. Finance Control Tower
**Question:** Is everything in finance running smoothly this month?

Key features:
- **Close Tracker** — Gantt-style stage pipeline (Pre-Close → Close) with % complete per stage
- At-risk and blocked task callouts with owner and days overdue
- **Reconciliation Exceptions** table — 23 open items, oldest 47 days, $1.2M+ total
- Sortable by age or amount
- Early warning banner when tasks slip

*Primary user: GCC Leader (daily during close), Function Heads*

---

### 🔬 3. Data Platform Health & Trust
**Question:** Can I trust the numbers before they go to HQ?

Key features:
- **Pipeline Grid** — 12 pipelines with status (fresh/stale/failed), last run time, owner
- **Metric Certification** — 11/15 metrics certified; 3 pending; 1 disputed
- Definition conflict alerts with resolution guidance
- Failed pipeline callout with affected metrics

*Primary user: Data Platform Owner (daily), GCC Leader (pre-meeting check)*

---

### 🤖 4. Ask AI
**Question:** Why did this metric move? What do I tell HQ?

Key features:
- Plain-English chat interface
- Tool-grounded answers — fetches only certified metrics
- Every answer includes **Evidence panel** (metric, value, source, certified status)
- **Citations** on every response (source system, certification date)
- Refuses to speculate when certified data is missing
- Suggested questions for common GCC scenarios

*Primary user: GCC Leader (ad hoc, pre-meeting), Function Heads*

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Browser (Next.js 14)                            │
│   GCC Value & Scale │ Finance Control Tower │ Data Health │ Ask AI   │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ HTTPS / JSON
┌───────────────────────────────▼─────────────────────────────────────┐
│                   FastAPI (Python 3.12)                              │
│  Auth(JWT/OIDC) │ /metrics │ /close │ /ai │ /export │ /health       │
└──────────┬───────────────────────────────────┬──────────────────────┘
           │                                   │
  ┌────────▼────────┐                 ┌────────▼────────┐
  │   Redis Cache   │                 │  Semantic Layer  │
  │   (5-min TTL)   │                 │  (Cube / dbt)    │
  └─────────────────┘                 └────────┬─────────┘
                                               │
                                    ┌──────────▼──────────┐
                                    │   PostgreSQL 16      │
                                    │   Star Schema Marts  │
                                    │   Row-Level Security │
                                    └──────────┬───────────┘
                                               │
                              ┌────────────────▼────────────────┐
                              │  Dagster Orchestration + dbt     │
                              │  Daily 06:00 IST · Hourly Close  │
                              └────────────────┬─────────────────┘
                                               │
                              ┌────────────────▼────────────────┐
                              │  Data Sources                    │
                              │  Workday │ Oracle │ Jira │ ADP   │
                              │  Excel / CSV uploads             │
                              └──────────────────────────────────┘
```

**Data flow (one request, end to end):**
1. User opens a view → Next.js calls FastAPI
2. FastAPI validates JWT + role + row scope
3. Checks Redis cache (hit → return); miss → queries semantic layer
4. Semantic layer (Cube) reads pre-aggregated star schema from PostgreSQL
5. API returns metric with trust metadata (source, owner, certified, as-of)
6. Next.js renders tiles — formats numbers, never calculates them

---

## ⚡ Quick Start (5 minutes)

**Prerequisites:** Docker Desktop and Git installed.

```bash
# 1. Clone the repository
git clone https://github.com/your-org/gcc-control-tower.git
cd gcc-control-tower

# 2. Copy environment file
cp .env.example .env
# No edits needed for local dev — defaults work out of the box

# 3. Start all services
docker compose up -d

# 4. Wait ~20 seconds for Postgres to be ready, then run migrations + seed
docker compose exec api alembic upgrade head
docker compose exec api python -m app.services.seed_service

# 5. Open the app
# Frontend: http://localhost:3000
# API docs: http://localhost:8000/docs
# Dagster:  http://localhost:3001
```

**Demo login:** `leader@gcc.example` / `demo123`

---

## Prerequisites

| Tool | Version | Why | Install |
|------|---------|-----|---------|
| Docker Desktop | ≥ 4.30 | Runs all services in containers | [docker.com](https://docker.com) |
| Git | Any | Version control | [git-scm.com](https://git-scm.com) |
| Node.js | ≥ 20 LTS | Frontend dev (optional without Docker) | [nodejs.org](https://nodejs.org) |
| pnpm | ≥ 9 | Package manager for Next.js | `npm i -g pnpm` |
| Python | ≥ 3.12 | Backend dev (optional without Docker) | [python.org](https://python.org) |

> **Note:** For local development, Docker Desktop is the only hard requirement. Node.js and Python are only needed if you want to run services outside Docker.

---

## Full Setup Guide

### macOS / Linux

```bash
# Install Docker Desktop (macOS)
brew install --cask docker

# Clone and start
git clone https://github.com/your-org/gcc-control-tower.git
cd gcc-control-tower
cp .env.example .env
docker compose up -d

# Check services are healthy
docker compose ps

# Run DB migrations and seed data
docker compose exec api alembic upgrade head
docker compose exec api python -m app.services.seed_service

# Open http://localhost:3000
```

### Windows

```powershell
# Install Docker Desktop from https://docker.com/products/docker-desktop
# Recommended: enable WSL2 backend in Docker Desktop settings

# In PowerShell (Admin):
git clone https://github.com/your-org/gcc-control-tower.git
cd gcc-control-tower
Copy-Item .env.example .env
docker compose up -d
docker compose exec api alembic upgrade head
docker compose exec api python -m app.services.seed_service
# Open http://localhost:3000
```

### Manual Setup (without Docker)

```bash
# 1. PostgreSQL 16
createdb gcc_control_tower
psql gcc_control_tower -c "CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"; CREATE EXTENSION IF NOT EXISTS pgcrypto;"

# 2. Redis
redis-server --daemonize yes

# 3. Backend (Python)
cd apps/api
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # edit DATABASE_URL and REDIS_URL
alembic upgrade head
python -m app.services.seed_service
uvicorn main:app --reload --port 8000

# 4. Frontend (Next.js)
cd apps/web
pnpm install
cp .env.example .env.local   # edit NEXT_PUBLIC_API_URL=http://localhost:8000
pnpm dev   # http://localhost:3000

# 5. Dagster (optional)
cd data/dagster
pip install -e .
dagster dev --port 3001
```

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | ✅ | `postgresql+asyncpg://gcc:...` | PostgreSQL async connection string |
| `POSTGRES_USER` | ✅ | `gcc` | Postgres username |
| `POSTGRES_PASSWORD` | ✅ | `gcc_dev_password` | Postgres password (**change in prod**) |
| `POSTGRES_DB` | ✅ | `gcc_control_tower` | Database name |
| `REDIS_URL` | ✅ | `redis://localhost:6379/0` | Redis connection URL |
| `SECRET_KEY` | ✅ | *must set* | JWT signing secret — 32+ chars |
| `ALGORITHM` | ✅ | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | ✅ | `480` | Token TTL (8 hours) |
| `OPENAI_API_KEY` | ❌ | *(empty)* | Optional. Ask AI uses mock answers when empty |
| `AI_MODEL` | ❌ | `gpt-4o-mini` | OpenAI model for Ask AI |
| `OIDC_ISSUER_URL` | ❌ | *(empty)* | SSO provider issuer (Entra ID, Okta, Google) |
| `OIDC_CLIENT_ID` | ❌ | *(empty)* | OIDC client ID |
| `OIDC_CLIENT_SECRET` | ❌ | *(empty)* | OIDC client secret |
| `S3_ENDPOINT_URL` | ❌ | `http://localhost:9000` | S3-compatible storage for uploads |
| `S3_BUCKET_NAME` | ❌ | `gcc-uploads` | Bucket for Excel/CSV uploads |
| `NEXT_PUBLIC_API_URL` | ✅ | `http://localhost:8000` | API URL for the browser |
| `NEXTAUTH_SECRET` | ✅ | *must set* | NextAuth secret — 32+ chars |
| `CORS_ORIGINS` | ✅ | `http://localhost:3000` | Comma-separated allowed origins |
| `ENVIRONMENT` | ✅ | `development` | `development` / `staging` / `production` |
| `LOG_LEVEL` | ❌ | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |

---

## User Roles & Demo Accounts

| Role | Access Level | Demo Email | Password |
|------|-------------|------------|----------|
| `gcc_leader` | All views, all 8 functions, export, Ask AI | `leader@gcc.example` | `demo123` |
| `function_head` | Own function only (Revenue Accounting), close tasks | `head@gcc.example` | `demo123` |
| `hq_stakeholder` | GCC Value & Scale + Executive Brief (read-only) | `hq@gcc.example` | `demo123` |
| `admin` | Everything + user management + audit log | `admin@gcc.example` | `admin123` |

**Row-Level Security:** `function_head` users see only their own function's reconciliation exceptions, tasks, and headcount data. Enforced at the API layer and in PostgreSQL RLS policies.

---

## Working with Mock Data

The pilot ships with fully seeded illustrative data — clearly labelled **"Illustrative data · Pilot"** in the UI.

**What's seeded:**
- 8 GCC functions with 12 months of headcount history (Oct 2025 – Nov 2026)
- November 2026 close run with 7 stages and ~80 tasks
- 23 reconciliation exceptions (ages 1–47 days, amounts $8K–$1.2M)
- 12 data pipelines with realistic freshness statuses
- 15 metrics with certification status (11 certified, 3 pending, 1 disputed)
- 3 active early warnings
- 4 demo users across all roles

**Reset seed data:**
```bash
docker compose exec api python -m app.services.seed_service --reset
# or
make reset
```

**Modify seed data:**
Edit `data/seed_generator/generate_seed_data.py` and re-run:
```bash
docker compose exec api python data/seed_generator/generate_seed_data.py
```

---

## Connecting Real Data Sources

The connector framework uses a standard ingestion contract. Each connector:
1. Extracts data from a source system
2. Lands raw data in the S3 landing zone with a manifest file
3. Dagster triggers dbt to transform it into the star schema

**Reference connectors provided:**
- `data/dagster/gcc_pipeline/assets/raw_data_assets.py` — PostgreSQL connector
- Excel/CSV upload via the Governed Upload endpoint (`POST /upload/file`)

**Adding a new connector:**

```python
# data/dagster/gcc_pipeline/assets/my_connector.py
from dagster import asset, Output

@asset(group_name="raw", required_resource_keys={"s3", "my_source"})
def raw_my_source(context) -> Output:
    data = context.resources.my_source.extract()
    manifest = {"source": "my_source", "rows": len(data), "extracted_at": now()}
    context.resources.s3.upload(data, f"raw/my_source/{today()}.parquet")
    context.resources.s3.upload(manifest, f"raw/my_source/{today()}.manifest.json")
    return Output(value=manifest, metadata={"row_count": len(data)})
```

**Ingestion manifest schema:**
```json
{
  "source": "workday_hris",
  "extracted_at": "2026-11-13T06:00:00Z",
  "rows": 847,
  "schema_version": "1.0",
  "certified": false,
  "checksum": "sha256:..."
}
```

---

## The AI Analyst (Ask AI)

Ask AI uses **tool-based grounding** — the LLM cannot answer directly from its training data. It must call certified-metric tools to fetch numbers, then compose an answer.

**How it works:**
1. User submits a question
2. The AI decides which tools to call (e.g., `get_metric`, `get_close_status`)
3. Tools fetch only certified data from the semantic layer
4. AI composes an answer, including the tool results verbatim as citations
5. Response includes an **Evidence panel** showing every data point used

**What it will NOT answer:**
- Questions requiring uncertified or disputed metrics
- Queries about PII (individual employee names, salaries)
- Anything requiring data not yet in the system

**With real OpenAI:**
```bash
# .env
OPENAI_API_KEY=sk-your-key
AI_MODEL=gpt-4o-mini   # or gpt-4o for higher quality
```

**Without OpenAI key:** Returns pre-written mock answers for the 2 most common questions. All other questions return a structured "insufficient certified data" response.

---

## API Reference

Base URL: `http://localhost:8000`

### Authentication

```bash
# Get JWT token
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=leader@gcc.example&password=demo123"

# Response:
# {"access_token":"eyJ...","token_type":"bearer","role":"gcc_leader","name":"Purav Shah"}

# Store token
TOKEN="eyJ..."
```

### Metrics

```bash
# Get a specific metric tile
curl http://localhost:8000/metrics/headcount_total \
  -H "Authorization: Bearer $TOKEN"

# List all metrics
curl http://localhost:8000/metrics/ \
  -H "Authorization: Bearer $TOKEN"
```

### Finance Close

```bash
# Get close overview
curl http://localhost:8000/close/overview \
  -H "Authorization: Bearer $TOKEN"

# Get all stages
curl http://localhost:8000/close/stages \
  -H "Authorization: Bearer $TOKEN"

# Get at-risk tasks
curl http://localhost:8000/close/tasks \
  -H "Authorization: Bearer $TOKEN"
```

### Reconciliation

```bash
# List exceptions (sorted by age by default)
curl "http://localhost:8000/recon/exceptions?sort_by=days_open" \
  -H "Authorization: Bearer $TOKEN"

# Sort by amount
curl "http://localhost:8000/recon/exceptions?sort_by=amount" \
  -H "Authorization: Bearer $TOKEN"
```

### Pipelines

```bash
# Pipeline status grid
curl http://localhost:8000/pipelines/ \
  -H "Authorization: Bearer $TOKEN"

# Pipeline summary
curl http://localhost:8000/pipelines/summary \
  -H "Authorization: Bearer $TOKEN"
```

### Ask AI

```bash
# Ask a question
curl -X POST http://localhost:8000/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"Why did attrition spike in Revenue Accounting?","session_id":"sess_1"}'

# Get suggested questions
curl http://localhost:8000/ai/suggested-questions \
  -H "Authorization: Bearer $TOKEN"
```

### Export

```bash
# Generate Executive Brief
curl -X POST http://localhost:8000/export/brief \
  -H "Authorization: Bearer $TOKEN"
```

### Health

```bash
curl http://localhost:8000/health
curl http://localhost:8000/health/detailed
# API docs
open http://localhost:8000/docs
```

---

## Data Layer (dbt + Dagster)

### dbt Models (3 layers)

```
data/dbt/models/
  staging/     → 1:1 with raw sources, cleaning only, no business logic
  intermediate/ → joins and business rules
  marts/       → star schema facts and dimensions for the semantic layer
```

**Key models:**
| Model | Layer | Description |
|-------|-------|-------------|
| `stg_headcount` | staging | Cleans HRIS extract |
| `stg_close_tasks` | staging | Normalises close task statuses |
| `fact_close_stage` | mart | One row per stage per close run with % complete |
| `fact_headcount_daily` | mart | Daily headcount snapshot by function |
| `fact_reconciliation` | mart | Exception ageing and amounts |
| `dim_function` | mart | GCC function dimension |
| `dim_metric` | mart | Metric catalogue with certification status |

**Run dbt locally:**
```bash
cd data/dbt
dbt deps
dbt build   # runs all models + tests
dbt test    # runs tests only
dbt docs generate && dbt docs serve  # lineage docs at http://localhost:8080
```

### Dagster Schedules

| Job | Schedule | Description |
|-----|----------|-------------|
| `full_refresh_job` | Daily 06:00 IST | Runs all connectors + full dbt build |
| `close_window_job` | Hourly (Nov 1–25) | Close task tracker refresh during close window |
| `file_upload_sensor` | Triggered | Fires when new Excel/CSV lands in S3 |

---

## Testing

```bash
# Run everything
make test

# Backend unit + integration tests
docker compose exec api pytest tests/ -v --cov=app --cov-report=term-missing

# Frontend type check + lint
cd apps/web
pnpm type-check
pnpm lint

# dbt tests
docker compose exec dagster dbt test --project-dir /data/dbt

# End-to-end (Playwright) — requires running stack
npx playwright install
npx playwright test tests/e2e/

# Load test (k6) — requires k6 installed
k6 run tests/load/k6_script.js
```

---

## Deployment

### Single-Server (Docker Compose)

```bash
# Production compose (no volume mounts, restart:always)
cp .env.example .env.prod
# Edit .env.prod: set strong SECRET_KEY, real DATABASE_URL, OPENAI_API_KEY, etc.
docker compose -f docker-compose.yml -f docker-compose.prod.yml --env-file .env.prod up -d
```

### Production Checklist

Before going live:
- [ ] `SECRET_KEY` is a 64-char random hex string
- [ ] `POSTGRES_PASSWORD` is changed from default
- [ ] `ENVIRONMENT=production` in .env
- [ ] HTTPS/TLS configured (nginx + Let's Encrypt)
- [ ] `OIDC_*` vars set for real SSO (Entra ID, Okta, or Google)
- [ ] `OPENAI_API_KEY` set for real Ask AI
- [ ] PostgreSQL backups scheduled (pg_dump or managed service PITR)
- [ ] Redis persistence enabled (`appendonly yes`)
- [ ] Monitoring: logs shipped to Datadog/CloudWatch/Loki
- [ ] Row-level security policies reviewed for your org structure
- [ ] `CORS_ORIGINS` set to your production domain only

### Cloud (AWS / GCP)

The app is stateless and container-native. Recommended:
- **AWS:** ECS Fargate (API + Web), RDS PostgreSQL 16, ElastiCache Redis
- **GCP:** Cloud Run (API + Web), Cloud SQL PostgreSQL, Memorystore Redis
- **Any:** Kubernetes with Helm chart (bring your own cluster)

---

## Security

### Authentication & Authorization
- **JWT tokens** — HS256, 8-hour expiry, signed with `SECRET_KEY`
- **OIDC/SSO** — Pluggable via `OIDC_*` env vars; Keycloak bundled for standalone deployments
- **Role-based access** — `admin > gcc_leader > function_head > hq_stakeholder`
- **Row-level security** — PostgreSQL RLS policies ensure function_heads only see their function's data

### Data Security
- All connections use TLS in production
- Data encrypted at rest (PostgreSQL, Redis, S3 — cloud-managed keys)
- Audit log: every state-changing API call recorded (who, what, when, from where)
- **Ask AI data exposure:** Only metric names + aggregated values sent to OpenAI. No PII, no raw transactions. Use `OIDC_PRIVATE_ENDPOINT` for private deployment option.

### What leaves the building (Ask AI)
Only these go to the LLM provider:
- The user's question text
- Metric names and values (e.g., `headcount_total: 847`)
- No employee names, no raw financials, no PII

---

## Troubleshooting

**1. Port 5432 already in use**
```bash
# Find and stop the conflicting process
sudo lsof -i :5432   # macOS/Linux
netstat -ano | findstr :5432   # Windows
docker compose stop postgres && docker compose start postgres
```

**2. API won't start — "DB not ready"**
```bash
docker compose logs api
# If "connection refused", wait 15s for postgres healthcheck to pass
docker compose restart api
```

**3. Seed data not appearing**
```bash
docker compose exec api python -m app.services.seed_service
# Check logs for errors
docker compose logs api --tail 50
```

**4. Ask AI returns "Service unavailable"**
- Check `OPENAI_API_KEY` is set in `.env`
- API falls back to mock answers automatically — check `/health/detailed`
- If mock answers also fail: `docker compose restart api`

**5. Charts not loading**
- Open browser DevTools → Console — look for CORS or 401 errors
- Ensure `NEXT_PUBLIC_API_URL` matches where the API is running
- Try `docker compose restart web`

**6. Login fails with valid credentials**
- Clear browser localStorage: DevTools → Application → Local Storage → Clear
- Try the demo login buttons on the login page
- Check API is running: `curl http://localhost:8000/health`

**7. Function head sees other function's data**
- Check the user's `function_name` field in the JWT payload
- Verify RLS policies are applied: `docker compose exec postgres psql -U gcc -c "\dp"`

**8. Pipeline shows stale data**
- In Dagster UI (localhost:3001), trigger a manual run of `full_refresh_job`
- Check S3/MinIO for raw files landing correctly

**9. Executive Brief export fails**
- In pilot mode, export returns JSON (not PDF). PDF requires WKHTMLTOPDF in production
- Check the API logs: `docker compose logs api --tail 20`

**10. Docker out of disk space**
```bash
docker system prune -a --volumes   # WARNING: removes all unused images + volumes
make reset   # Rebuilds from scratch with fresh seed data
```

---

## Glossary

| Term | Meaning |
|------|---------|
| **GCC** | Global Capability Centre — a company-owned offshore delivery centre (not outsourcing) |
| **GCC Leader** | India-based finance leader reporting to US CFO; primary user of this product |
| **HQ** | US headquarters; sets strategy, decides scope expansion |
| **Close / Month-end close** | The monthly process of finalising financial books (journal entries → reconciliation → approval) |
| **Close stage** | One phase of the close process (Pre-Close, Journal Entries, Intercompany, Reconciliation, Review, Approval, Close) |
| **Reconciliation** | Matching two sets of records to confirm they agree (e.g., bank statement vs. GL) |
| **Reconciliation exception** | A reconciling item that doesn't match and must be investigated or written off |
| **SLA** | Service Level Agreement — a target for how fast/accurately a function delivers its work |
| **FTE** | Full-Time Equivalent — a measure of headcount normalised to full-time roles |
| **Certification** | A metric is "certified" when its definition is agreed, its source is reliable, and an owner has signed off |
| **dbt** | Data Build Tool — SQL-based transformation framework; models, tests, and lineage docs |
| **Dagster** | Data orchestration platform — schedules, runs, and monitors data pipelines |
| **Semantic layer** | A governed abstraction over the data warehouse; defines metrics once, used everywhere |
| **Star schema** | A data warehouse pattern: one fact table (e.g., `fact_close_stage`) surrounded by dimension tables (e.g., `dim_function`) |
| **Row-level security (RLS)** | Database feature that restricts which rows a user can see based on their identity |
| **OIDC** | OpenID Connect — federated identity standard used for SSO (Entra ID, Okta, Google) |
| **JWT** | JSON Web Token — a signed token used to authenticate API requests |
| **Early warning** | A system-generated alert when a metric or process goes off-track before it becomes a crisis |
| **Executive Brief** | A one-page export summarising the five HQ questions, generated from certified dashboard data |
| **Pipeline freshness** | Whether a data pipeline has run recently enough that its output metrics are still reliable |
| **Tool calling** | AI technique where the LLM invokes predefined functions (tools) to fetch real data before composing its answer |
| **Hallucination** | When an AI generates plausible-sounding but false information — prevented here by grounding answers in certified data |
| **TTM** | Trailing Twelve Months — the most recent 12-month period |

---

## License

MIT License — see [LICENSE](LICENSE)

---

*Built with ❤️ for India GCC finance leaders · November 2026 · Pilot release*
