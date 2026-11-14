# GCC Control Tower — AI Context File

> Share this file with any AI assistant to get instant, full context about this product.
> Last updated: November 2026 · Version 1.0 · Pilot release

---

## Product in One Sentence

GCC Control Tower is a production-ready Next.js 14 + FastAPI dashboard that gives India GCC finance leaders a single trusted view of organisational performance, month-end close status, data pipeline health, and AI-powered insights — all grounded in certified metrics.

---

## The Problem It Solves

1. **Fragmented data** — Finance, HR, project, and analytics data lives in Workday, Oracle, Jira, Tableau, and spreadsheets. No single view exists.
2. **No trust in numbers** — 58% of CFOs cite data inconsistency as a top pain. HQ meetings are derailed by number disagreements.
3. **Hard to prove value** — India GCCs struggle to show HQ concrete evidence (cost savings, scope growth, automation impact) to earn more responsibility.

---

## The Four Views (Core Product)

| View | URL | Question Answered | Verb | Primary User |
|------|-----|-------------------|------|--------------|
| GCC Value & Scale | `/dashboard/value-scale` | Are we growing efficiently? | Prove | GCC Leader, HQ Viewer |
| Finance Control Tower | `/dashboard/finance` | Is finance running smoothly? | Explain | GCC Leader, Function Heads |
| Data Platform Health | `/dashboard/data-health` | Can I trust these numbers? | Trust | Data Platform Owner |
| Ask AI | `/dashboard/ask-ai` | Why did this metric move? | See | GCC Leader |

---

## Full Tech Stack

| Layer | Technology | Version | Notes |
|-------|-----------|---------|-------|
| Frontend | Next.js + React + TypeScript | 14 / 18 / 5.5 | App Router, strict mode |
| UI | Tailwind CSS + custom design tokens | 3.4 | No UI library dependency |
| Charts | Recharts | 2.12 | Bar, Line, Area charts |
| Data fetching | TanStack Query | 5 | Caching, retries, stale-while-revalidate |
| Backend | FastAPI + Pydantic v2 | 0.115 / 2.8 | Python 3.12, fully typed |
| ORM | SQLAlchemy 2 + Alembic | 2.0 / 1.13 | Async, versioned migrations |
| Database | PostgreSQL 16 | 16 | Star schema, RLS, managed service |
| Cache | Redis 7 | 7 | Query result cache (5-min TTL) |
| Transforms | dbt Core | 1.8 | 3 layers: staging → intermediate → marts |
| Orchestration | Dagster | 1.9 | Assets, freshness checks, sensors |
| Auth | JWT (HS256) + OIDC | — | Pluggable: Entra ID, Okta, Google, Keycloak |
| AI | OpenAI GPT-4o-mini | — | Tool-based grounding; mock fallback |
| Container | Docker + Compose | — | One `docker compose up -d` to run all |
| CI/CD | GitHub Actions | — | Lint, type-check, test, build on PR |

---

## Repository Structure

```
gcc-control-tower/
├── apps/
│   ├── web/                     # Next.js 14 frontend
│   │   └── src/
│   │       ├── app/             # App Router pages
│   │       │   ├── page.tsx     # Login page
│   │       │   └── dashboard/   # 4 views + layout
│   │       ├── components/
│   │       │   ├── dashboard/   # KPICard, CloseTracker, ChatInterface, etc.
│   │       │   ├── layout/      # Sidebar, TopBar
│   │       │   └── ui/          # Button, Card, Badge primitives
│   │       └── lib/
│   │           ├── mock-data.ts # All seed data (8 functions, 23 exceptions, etc.)
│   │           ├── types.ts     # TypeScript interfaces
│   │           └── utils.ts     # formatNumber, statusBg, timeAgo
│   └── api/                     # FastAPI backend
│       ├── main.py              # App entrypoint, routers, CORS
│       ├── requirements.txt
│       └── app/
│           ├── core/            # config, security, database, cache
│           ├── models/          # SQLAlchemy models
│           ├── schemas/         # Pydantic request/response models
│           ├── routers/         # auth, metrics, close, recon, pipelines, ai, export
│           └── services/        # seed_service, ai_service, metric_service
├── data/
│   ├── dbt/                     # SQL transformation models
│   │   └── models/
│   │       ├── staging/         # stg_headcount, stg_close_tasks, etc.
│   │       └── marts/           # fact_close_stage, dim_function, etc.
│   ├── dagster/                 # Pipeline orchestration
│   │   └── gcc_pipeline/
│   │       ├── assets/          # raw_data_assets, dbt_assets
│   │       └── schedules/       # daily_refresh, hourly_close
│   └── seed_generator/
│       └── generate_seed_data.py  # Standalone script: python generate_seed_data.py
├── infra/
│   ├── docker/                  # Dockerfiles + postgres-init.sql
│   └── terraform/               # Cloud infrastructure as code
├── tests/
│   ├── e2e/                     # Playwright end-to-end tests
│   └── load/                    # k6 load test script
├── docker-compose.yml           # Full local dev stack
├── docker-compose.prod.yml      # Production overrides
├── .env.example                 # All env vars documented
├── Makefile                     # dev, seed, migrate, test, lint, build
└── README.md                    # Full setup and reference guide
```

---

## Key Architecture Decisions

| # | Decision | Rationale |
|---|----------|-----------|
| 1 | **One semantic layer** (Cube/dbt) | Dashboard and AI read the same named measures. Metric defined once, never duplicated. |
| 2 | **Mock data first, real connectors later** | Pilot validates the product hypothesis before investing in data integration. Same ingestion contract used for both. |
| 3 | **PostgreSQL only (no data warehouse)** | GCC organisations are 100–5,000 people; millions of rows. PostgreSQL 16 with star schema is sufficient. Clean upgrade path to Snowflake/BigQuery if volume demands. |
| 4 | **FastAPI over Node.js backend** | Python aligns with the data/AI team's stack. FastAPI + Pydantic provides excellent typed validation. |
| 5 | **Tool-based AI grounding** | LLM calls predefined tools to fetch certified metrics. Cannot hallucinate numbers. Citations on every answer. |
| 6 | **Redis cache on all GET /metrics/** | Star schema queries are fast but dashboards open multiple tiles simultaneously. Cache prevents redundant DB hits. 5-minute TTL balances freshness vs. load. |
| 7 | **Row-level security at DB layer** | Function heads restricted at PostgreSQL RLS level, not just application layer. Defence in depth. |
| 8 | **dbt tests gate every load** | If any required dbt test fails, the pipeline stops and the previous marts stay live. Bad data never reaches the screen. |
| 9 | **Trust metadata on every metric** | Every tile shows source, owner, certification status, and last-updated time. Trust is a first-class UI concern. |
| 10 | **Role hierarchy: admin > gcc_leader > function_head > hq_stakeholder** | Maps directly to real org roles. HQ viewers get a curated read-only view; function heads see only their domain. |

---

## Data Flow (Complete)

```
Source System (Workday / Oracle / Jira)
    ↓  [Dagster connector runs at 06:00 IST]
S3 Landing Zone (raw Parquet + manifest JSON)
    ↓  [Dagster triggers dbt]
PostgreSQL: raw schema (3NF)
    ↓  [dbt staging models]
PostgreSQL: staging schema (cleaned, typed, tested)
    ↓  [dbt intermediate models]
PostgreSQL: intermediate schema (business rules applied)
    ↓  [dbt mart models]
PostgreSQL: mart schema (star schema, pre-aggregated)
    ↓  [Cube semantic layer reads marts]
Redis Cache (5-min TTL per metric)
    ↑  ↓  [FastAPI checks cache; miss → query Cube]
FastAPI (applies JWT auth + RLS)
    ↓  [returns MetricTile with trust metadata]
Next.js (renders tiles; formats, never calculates)
    ↓  [displayed to GCC Leader]
```

---

## Mock Data Summary

| Entity | Count | Key Details |
|--------|-------|-------------|
| GCC Functions | 8 | Data & Analytics (142), AI/ML (98), Revenue Accounting (156), Tax (67), Finance Ops (134), Monetization (89), MDM (78), Business Insights (83) |
| Headcount history | 13 months | Oct 2025 – Nov 2026, per function |
| Close stages | 7 | Pre-Close 100% → Close 0% (Nov 2026 in progress) |
| Close tasks (flagged) | 6 | 2 at-risk in Journal Entries, 1 blocked in Intercompany, 3 at-risk in Reconciliation |
| Reconciliation exceptions | 23 | Ages 1–47 days; amounts $8.9K–$1.2M; oldest is escalated |
| Data pipelines | 12 | 8 fresh, 2 stale (HRIS/MDM), 2 failed (BI/Vendor Invoice) |
| Metrics | 15 | 11 certified, 3 pending, 1 disputed (3 definition conflicts) |
| Early warnings | 3 | Recon at risk, 2 JE tasks overdue, HRIS pipeline stale |
| Demo users | 4 | leader (gcc_leader), head (function_head/RevAcctg), hq (hq_stakeholder), admin |

**Demo credentials:**

| User | Email | Password | Role |
|------|-------|----------|------|
| Purav Shah | `leader@gcc.example` | `demo123` | `gcc_leader` |
| Ravi Verma | `head@gcc.example` | `demo123` | `function_head` (Revenue Accounting) |
| Jane Miller | `hq@gcc.example` | `demo123` | `hq_stakeholder` |
| Admin | `admin@gcc.example` | `admin123` | `admin` |

---

## API Endpoints Quick Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/token` | ❌ | Get JWT token (form: username, password) |
| GET | `/auth/me` | ✅ | Current user info |
| GET | `/metrics/` | ✅ | List all metric tiles |
| GET | `/metrics/{name}` | ✅ | Single metric tile (e.g., `headcount_total`) |
| GET | `/close/overview` | ✅ | Close progress summary |
| GET | `/close/stages` | ✅ | All 7 close stages with % complete |
| GET | `/close/tasks` | ✅ | Flagged tasks (at-risk, blocked) |
| GET | `/recon/exceptions` | ✅ | Reconciliation exceptions (sort_by param) |
| GET | `/recon/summary` | ✅ | Exception counts and totals |
| GET | `/pipelines/` | ✅ | All 12 pipeline statuses |
| GET | `/pipelines/summary` | ✅ | Counts by status |
| GET | `/workforce/summary` | ✅ | Function-level headcount + attrition (RLS applied) |
| GET | `/workforce/totals` | ✅ | GCC-wide aggregates |
| POST | `/ai/chat` | ✅ | Ask AI a question (body: `{question, session_id}`) |
| GET | `/ai/suggested-questions` | ✅ | Pre-built question suggestions |
| POST | `/export/brief` | ✅ | Generate Executive Brief |
| GET | `/health` | ❌ | Service health check |
| GET | `/health/detailed` | ❌ | Health with DB + Redis status |
| GET | `/docs` | ❌ | Swagger UI (auto-generated) |

---

## Common Development Tasks

### Add a new metric
```typescript
// apps/web/src/lib/mock-data.ts
export const METRIC_TILES: MetricTile[] = [
  ...existing,
  {
    name: 'my_new_metric',
    displayName: 'My New Metric',
    value: 42,
    unit: 'items',
    target: 50,
    trend: MONTHS.map((d, i) => ({ date: d, value: 38 + i })),
    deltaPct: 10.5,
    deltaDirection: 'up',
    trust: { source: 'Internal', owner: 'Owner Name', certification: 'certified', asOf: '2026-11-13T00:00:00Z', freshnessOk: true },
  },
];
```

```python
# apps/api/app/routers/metrics.py — add to METRICS dict
METRICS["my_new_metric"] = MetricTile(
    name="my_new_metric", display_name="My New Metric", value=42, unit="items", target=50,
    trend=[TrendPoint(date=d, value=38+i) for i, d in enumerate(MONTHS)],
    delta_pct=10.5, delta_direction="up",
    trust=TrustMeta(source="Internal", owner="Owner", certification="certified",
                    as_of="2026-11-13T00:00:00Z", freshness_ok=True),
)
```

### Add a new dashboard view
```bash
# 1. Create the page
mkdir -p apps/web/src/app/dashboard/my-view
touch apps/web/src/app/dashboard/my-view/page.tsx

# 2. Add to sidebar navigation
# Edit apps/web/src/components/layout/Sidebar.tsx → NAV_ITEMS array

# 3. Add API router if needed
touch apps/api/app/routers/my_view.py
# Register in apps/api/main.py: app.include_router(my_view.router, prefix="/my-view")
```

### Add a dbt model
```sql
-- data/dbt/models/marts/fact_my_model.sql
{{ config(materialized='table') }}
select
    fn.function_id,
    fn.function_name,
    count(*) as my_count,
    current_timestamp as _dbt_updated_at
from {{ ref('int_my_intermediate') }} src
join {{ ref('dim_function') }} fn using (function_id)
group by 1, 2
```

### Reset and reseed
```bash
make reset     # stops services, clears volumes, restarts, migrates, seeds
# or manually:
docker compose down -v
docker compose up -d
sleep 20
docker compose exec api alembic upgrade head
docker compose exec api python -m app.services.seed_service
```

---

## Known V1 Limitations

| Area | Limitation | Planned Fix |
|------|-----------|-------------|
| AI | Mock answers for unrecognised questions | Real tool-calling LLM integration in V2 |
| Export | JSON output only; no PDF | WKHTMLTOPDF or WeasyPrint in V2 |
| Upload | No governed Excel/CSV upload UI | Drag-drop upload page in V2 |
| Connectors | Only 2 reference connectors | 8 connectors planned (Workday, Oracle, Jira, Tableau, ADP, Salesforce, Netsuite, SAP) |
| Auth | JWT only; OIDC vars present but not wired | Full OIDC flow in V2 |
| Cube | Direct PostgreSQL queries; Cube layer mocked | Cube deployment in V2 |
| Alembic | Migration stubs exist; not auto-run | Auto-migrate on startup in V2 |
| Mobile | Summary + Warnings + Ask AI only | Full mobile layout in V2 |

---

## Glossary

| Term | Meaning |
|------|---------|
| GCC | Global Capability Centre — company-owned offshore centre |
| Close | Month-end close process — finalising financial books |
| Reconciliation | Matching two record sets to confirm agreement |
| Recon exception | An unmatched item requiring investigation |
| Certification | A metric formally approved by its owner as reliable |
| dbt | Data Build Tool — SQL transformation framework |
| Dagster | Pipeline orchestration platform |
| Semantic layer | Governed metric definitions (one definition per metric) |
| Star schema | Fact tables + dimension tables in a data warehouse |
| RLS | Row-Level Security — PostgreSQL feature for data isolation |
| JWT | JSON Web Token — API authentication mechanism |
| OIDC | OpenID Connect — SSO standard (Entra ID, Okta, Google) |
| Tool calling | LLM technique: model calls predefined functions to fetch real data |
| Trust metadata | Source, owner, certification, last-updated shown on every metric |
| Early warning | Auto-generated alert before a metric becomes a crisis |
| Executive Brief | One-page HQ-ready export of the five key questions |
| FTE | Full-Time Equivalent headcount measure |
| TTM | Trailing Twelve Months |
| SLA | Service Level Agreement — delivery performance target |
