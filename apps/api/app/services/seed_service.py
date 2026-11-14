"""
seed_service.py — GCC Control Tower seed data service.

Run directly:
    cd apps/api
    python -m app.services.seed_service

Or import and call:
    from app.services.seed_service import run_seed
    asyncio.run(run_seed())

Inserts ALL illustrative pilot data into PostgreSQL.  Idempotent: re-running
clears and re-inserts.  Every piece of data is labelled with source="Illustrative
data · Pilot" per product spec.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

import asyncpg

from app.core.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _hash_pw(plain: str) -> str:
    """Simple SHA-256 hash for demo passwords (bcrypt used in prod router)."""
    # Keep consistent with security.py which uses passlib bcrypt.
    # For seeding we store the passlib hash format directly.
    from passlib.context import CryptContext
    pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    return pwd_ctx.hash(plain)


UTC = timezone.utc


def _now() -> datetime:
    return datetime.now(UTC)


def _date(d: str) -> date:
    return date.fromisoformat(d)


# ---------------------------------------------------------------------------
# seed data
# ---------------------------------------------------------------------------

USERS = [
    {
        "email": "leader@gcc.example",
        "full_name": "Purav Shah",
        "password": "demo123",
        "role": "gcc_leader",
        "function_id": None,
    },
    {
        "email": "head@gcc.example",
        "full_name": "Ravi Verma",
        "password": "demo123",
        "role": "function_head",
        "function_code": "REVENUE_ACCT",
    },
    {
        "email": "hq@gcc.example",
        "full_name": "Jane Miller",
        "password": "demo123",
        "role": "hq_stakeholder",
        "function_id": None,
    },
    {
        "email": "admin@gcc.example",
        "full_name": "Admin",
        "password": "admin123",
        "role": "admin",
        "function_id": None,
    },
]

FUNCTIONS = [
    {"code": "DATA_ANALYTICS",   "name": "Data & Analytics",    "cost_center": "CC-DA-001",  "headcount": 142},
    {"code": "AI_ML",            "name": "AI/ML Engineering",   "cost_center": "CC-AI-002",  "headcount": 98},
    {"code": "REVENUE_ACCT",     "name": "Revenue Accounting",  "cost_center": "CC-RA-003",  "headcount": 156},
    {"code": "TAX",              "name": "Tax",                 "cost_center": "CC-TX-004",  "headcount": 67},
    {"code": "FINANCE_OPS",      "name": "Finance Operations",  "cost_center": "CC-FO-005",  "headcount": 134},
    {"code": "MONETIZATION",     "name": "Monetization",        "cost_center": "CC-MN-006",  "headcount": 89},
    {"code": "MDM",              "name": "Master Data Mgmt",    "cost_center": "CC-MD-007",  "headcount": 78},
    {"code": "BUS_INSIGHTS",     "name": "Business Insights",   "cost_center": "CC-BI-008",  "headcount": 83},
]

# Headcount monthly snapshots: Nov-2025 through Nov-2026 (13 months)
HEADCOUNT_TIMELINE = [
    # (year, month, [hc per function in FUNCTIONS order])
    (2025, 11, [128, 82, 141, 59, 118, 74, 65, 71]),
    (2025, 12, [130, 85, 143, 60, 120, 76, 66, 72]),
    (2026,  1, [133, 87, 145, 61, 122, 78, 67, 74]),
    (2026,  2, [135, 89, 147, 62, 124, 79, 68, 75]),
    (2026,  3, [136, 90, 149, 63, 126, 81, 69, 77]),
    (2026,  4, [137, 92, 150, 63, 128, 82, 70, 78]),
    (2026,  5, [138, 93, 151, 64, 129, 83, 71, 79]),
    (2026,  6, [139, 94, 152, 64, 130, 84, 72, 80]),
    (2026,  7, [140, 95, 153, 65, 131, 85, 73, 81]),
    (2026,  8, [140, 96, 154, 65, 132, 86, 74, 81]),
    (2026,  9, [141, 97, 155, 66, 133, 87, 76, 82]),
    (2026, 10, [141, 97, 155, 66, 133, 88, 77, 82]),
    (2026, 11, [142, 98, 156, 67, 134, 89, 78, 83]),
]

CLOSE_STAGES = [
    {
        "name": "Pre-Close Activities",
        "display_order": 1,
        "planned_start": "2026-11-01",
        "planned_end": "2026-11-05",
        "actual_start": "2026-11-01",
        "actual_end": "2026-11-05",
        "completion_pct": "100.00",
        "status": "complete",
        "tasks_total": 15,
        "tasks_complete": 15,
        "at_risk_count": 0,
    },
    {
        "name": "Journal Entries",
        "display_order": 2,
        "planned_start": "2026-11-06",
        "planned_end": "2026-11-10",
        "actual_start": "2026-11-06",
        "actual_end": None,
        "completion_pct": "87.00",
        "status": "in_progress",
        "tasks_total": 23,
        "tasks_complete": 20,
        "at_risk_count": 2,
    },
    {
        "name": "Intercompany",
        "display_order": 3,
        "planned_start": "2026-11-08",
        "planned_end": "2026-11-12",
        "actual_start": "2026-11-08",
        "actual_end": None,
        "completion_pct": "72.00",
        "status": "in_progress",
        "tasks_total": 11,
        "tasks_complete": 8,
        "at_risk_count": 1,
    },
    {
        "name": "Reconciliation",
        "display_order": 4,
        "planned_start": "2026-11-10",
        "planned_end": "2026-11-15",
        "actual_start": "2026-11-10",
        "actual_end": None,
        "completion_pct": "45.00",
        "status": "in_progress",
        "tasks_total": 42,
        "tasks_complete": 19,
        "at_risk_count": 3,
    },
    {
        "name": "Review & Approval",
        "display_order": 5,
        "planned_start": "2026-11-16",
        "planned_end": "2026-11-20",
        "actual_start": None,
        "actual_end": None,
        "completion_pct": "0.00",
        "status": "not_started",
        "tasks_total": 8,
        "tasks_complete": 0,
        "at_risk_count": 0,
    },
    {
        "name": "Financial Reporting",
        "display_order": 6,
        "planned_start": "2026-11-21",
        "planned_end": "2026-11-25",
        "actual_start": None,
        "actual_end": None,
        "completion_pct": "0.00",
        "status": "not_started",
        "tasks_total": 6,
        "tasks_complete": 0,
        "at_risk_count": 0,
    },
    {
        "name": "Close & Archive",
        "display_order": 7,
        "planned_start": "2026-11-26",
        "planned_end": "2026-11-28",
        "actual_start": None,
        "actual_end": None,
        "completion_pct": "0.00",
        "status": "not_started",
        "tasks_total": 4,
        "tasks_complete": 0,
        "at_risk_count": 0,
    },
]

RECON_EXCEPTIONS = [
    {"function_code": "REVENUE_ACCT", "account_code": "1200-001", "account_name": "Accounts Receivable - Google Ads",
     "variance": "245000.00", "aging": 15, "status": "open",       "assignee": "Anjali Patel"},
    {"function_code": "REVENUE_ACCT", "account_code": "2100-003", "account_name": "Deferred Revenue - Cloud",
     "variance": "189500.00", "aging": 8,  "status": "in_progress","assignee": "Rohit Kumar"},
    {"function_code": "REVENUE_ACCT", "account_code": "1300-007", "account_name": "Interco Receivable - EMEA",
     "variance": "92300.00",  "aging": 22, "status": "escalated",  "assignee": "Meera Nair"},
    {"function_code": "FINANCE_OPS",  "account_code": "5200-012", "account_name": "Accrued Expenses - Vendor",
     "variance": "67800.00",  "aging": 5,  "status": "in_progress","assignee": "Sanjay Gupta"},
    {"function_code": "TAX",          "account_code": "2400-001", "account_name": "GST Input Credit",
     "variance": "34200.00",  "aging": 31, "status": "open",       "assignee": "Deepa Krishnan"},
    {"function_code": "TAX",          "account_code": "2400-002", "account_name": "TDS Payable",
     "variance": "12700.00",  "aging": 12, "status": "resolved",   "assignee": "Pradeep Verma"},
    {"function_code": "MDM",          "account_code": "1500-004", "account_name": "Prepaid Expenses - Software",
     "variance": "28900.00",  "aging": 7,  "status": "in_progress","assignee": "Kavitha Rao"},
    {"function_code": "REVENUE_ACCT", "account_code": "1200-015", "account_name": "AR - YouTube Premium",
     "variance": "156000.00", "aging": 18, "status": "open",       "assignee": "Nitin Sharma"},
    {"function_code": "FINANCE_OPS",  "account_code": "2200-006", "account_name": "Accounts Payable - Infra",
     "variance": "43500.00",  "aging": 3,  "status": "in_progress","assignee": "Suresh Pillai"},
    {"function_code": "REVENUE_ACCT", "account_code": "1200-022", "account_name": "AR - Google Workspace",
     "variance": "78200.00",  "aging": 10, "status": "open",       "assignee": "Priya Iyer"},
    {"function_code": "BUS_INSIGHTS", "account_code": "6100-003", "account_name": "Cost Allocation - Shared Services",
     "variance": "22100.00",  "aging": 6,  "status": "in_progress","assignee": "Amit Joshi"},
    {"function_code": "FINANCE_OPS",  "account_code": "5300-009", "account_name": "Employee Benefits Accrual",
     "variance": "19800.00",  "aging": 4,  "status": "open",       "assignee": "Rekha Menon"},
    {"function_code": "MONETIZATION","account_code": "4100-001", "account_name": "Revenue - In-App Purchases",
     "variance": "134500.00", "aging": 14, "status": "open",       "assignee": "Vinod Nair"},
    {"function_code": "MONETIZATION","account_code": "4100-002", "account_name": "Revenue - Subscription",
     "variance": "56700.00",  "aging": 9,  "status": "in_progress","assignee": "Shalini Rao"},
    {"function_code": "DATA_ANALYTICS","account_code": "7200-001","account_name": "Capex - Data Platform",
     "variance": "89300.00",  "aging": 20, "status": "open",       "assignee": "Kiran Patel"},
    {"function_code": "REVENUE_ACCT", "account_code": "1200-031", "account_name": "AR - Maps API",
     "variance": "45600.00",  "aging": 11, "status": "in_progress","assignee": "Anjali Patel"},
    {"function_code": "TAX",          "account_code": "2500-001", "account_name": "Withholding Tax - US",
     "variance": "23400.00",  "aging": 16, "status": "open",       "assignee": "Deepa Krishnan"},
    {"function_code": "FINANCE_OPS",  "account_code": "5100-005", "account_name": "Payroll Clearing",
     "variance": "7800.00",   "aging": 2,  "status": "resolved",   "assignee": "Suresh Pillai"},
    {"function_code": "MDM",          "account_code": "1600-002", "account_name": "Fixed Assets - Leasehold",
     "variance": "112000.00", "aging": 25, "status": "escalated",  "assignee": "Kavitha Rao"},
    {"function_code": "BUS_INSIGHTS", "account_code": "6200-001", "account_name": "Mgmt Fee Allocation",
     "variance": "31200.00",  "aging": 8,  "status": "open",       "assignee": "Amit Joshi"},
    {"function_code": "AI_ML",        "account_code": "7300-001", "account_name": "R&D Capex - GPU Infra",
     "variance": "267000.00", "aging": 30, "status": "escalated",  "assignee": "Ravi Krishnamurthy"},
    {"function_code": "AI_ML",        "account_code": "7300-002", "account_name": "R&D Opex - Cloud Compute",
     "variance": "98500.00",  "aging": 13, "status": "open",       "assignee": "Ravi Krishnamurthy"},
    {"function_code": "REVENUE_ACCT", "account_code": "1200-045", "account_name": "AR - GCP Marketplace",
     "variance": "183400.00", "aging": 19, "status": "in_progress","assignee": "Rohit Kumar"},
]

PIPELINES = [
    {"code": "hcm_daily_sync",    "name": "HCM Daily Sync",           "function_code": "FINANCE_OPS",   "source": "Workday",    "dest": "gcc_dw",   "status": "fresh",   "sla_hours": 2.0,  "is_critical": True,  "rows": 847,   "duration": 142},
    {"code": "erp_je_extract",    "name": "ERP Journal Entry Extract", "function_code": "REVENUE_ACCT",  "source": "SAP S/4",    "dest": "gcc_dw",   "status": "fresh",   "sla_hours": 1.0,  "is_critical": True,  "rows": 23456, "duration": 287},
    {"code": "ads_revenue_feed",  "name": "Ads Revenue Feed",          "function_code": "REVENUE_ACCT",  "source": "Ads API",    "dest": "gcc_dw",   "status": "stale",   "sla_hours": 4.0,  "is_critical": True,  "rows": 0,     "duration": 0},
    {"code": "recon_engine",      "name": "Reconciliation Engine",     "function_code": "REVENUE_ACCT",  "source": "gcc_dw",     "dest": "recon_db", "status": "fresh",   "sla_hours": 6.0,  "is_critical": True,  "rows": 1823,  "duration": 423},
    {"code": "tax_data_pull",     "name": "Tax Data Pull",             "function_code": "TAX",           "source": "Oracle Tax", "dest": "gcc_dw",   "status": "failed",  "sla_hours": 3.0,  "is_critical": False, "rows": 0,     "duration": 0},
    {"code": "mdm_entity_sync",   "name": "MDM Entity Sync",           "function_code": "MDM",           "source": "MDM Hub",    "dest": "gcc_dw",   "status": "fresh",   "sla_hours": 8.0,  "is_critical": False, "rows": 234,   "duration": 67},
    {"code": "ml_feature_store",  "name": "ML Feature Store Update",   "function_code": "AI_ML",         "source": "BQ",         "dest": "vertex",   "status": "running", "sla_hours": 2.0,  "is_critical": True,  "rows": 0,     "duration": 0},
    {"code": "bi_datamart",       "name": "BI Data Mart Refresh",      "function_code": "BUS_INSIGHTS",  "source": "gcc_dw",     "dest": "looker",   "status": "fresh",   "sla_hours": 4.0,  "is_critical": False, "rows": 15234, "duration": 892},
    {"code": "icap_settlement",   "name": "IC AP Settlement Feed",     "function_code": "FINANCE_OPS",   "source": "SAP",        "dest": "gcc_dw",   "status": "stale",   "sla_hours": 2.0,  "is_critical": True,  "rows": 0,     "duration": 0},
    {"code": "monetization_rprt", "name": "Monetization Report Feed",  "function_code": "MONETIZATION",  "source": "BQ",         "dest": "gcc_dw",   "status": "fresh",   "sla_hours": 6.0,  "is_critical": False, "rows": 5612,  "duration": 234},
    {"code": "da_analytics_etl",  "name": "Analytics ETL Pipeline",   "function_code": "DATA_ANALYTICS","source": "Kafka",      "dest": "BQ",       "status": "fresh",   "sla_hours": 1.0,  "is_critical": True,  "rows": 892341,"duration": 1203},
    {"code": "close_status_sync", "name": "Close Status Sync",         "function_code": None,            "source": "SAP",        "dest": "gcc_app",  "status": "fresh",   "sla_hours": 0.5,  "is_critical": True,  "rows": 91,    "duration": 23},
]

METRICS = [
    {
        "code": "headcount_total",
        "name": "Total Headcount",
        "category": "Workforce",
        "current_value": "847.00",
        "previous_value": "831.00",
        "target_value": "900.00",
        "unit": "people",
        "trend_direction": "up",
        "trend_pct": "1.92",
        "sparkline": [782, 795, 801, 810, 816, 820, 822, 827, 831, 833, 835, 840, 847],
        "source": "Workday (HCM)",
        "owner": "HRBP GCC",
        "certified": True,
    },
    {
        "code": "open_roles",
        "name": "Open Roles",
        "category": "Workforce",
        "current_value": "53.00",
        "previous_value": "61.00",
        "target_value": "30.00",
        "unit": "roles",
        "trend_direction": "down",
        "trend_pct": "-13.11",
        "sparkline": [78, 74, 70, 68, 65, 63, 61, 60, 59, 57, 56, 54, 53],
        "source": "Workday (Recruiting)",
        "owner": "Talent Acquisition",
        "certified": True,
    },
    {
        "code": "close_progress",
        "name": "Nov-26 Close Progress",
        "category": "Close",
        "current_value": "67.00",
        "previous_value": "54.00",
        "target_value": "100.00",
        "unit": "%",
        "trend_direction": "up",
        "trend_pct": "24.07",
        "sparkline": [0, 15, 28, 42, 54, 60, 67],
        "source": "Close Management System",
        "owner": "Corporate Accounting",
        "certified": True,
    },
    {
        "code": "recon_exceptions_open",
        "name": "Open Recon Exceptions",
        "category": "Close",
        "current_value": "18.00",
        "previous_value": "23.00",
        "target_value": "0.00",
        "unit": "items",
        "trend_direction": "down",
        "trend_pct": "-21.74",
        "sparkline": [31, 29, 27, 26, 25, 24, 23, 22, 21, 20, 19, 19, 18],
        "source": "Reconciliation Engine",
        "owner": "Revenue Accounting",
        "certified": False,
    },
    {
        "code": "pipeline_health",
        "name": "Pipeline Health",
        "category": "Data Platform",
        "current_value": "75.00",
        "previous_value": "83.00",
        "target_value": "98.00",
        "unit": "%",
        "trend_direction": "down",
        "trend_pct": "-9.64",
        "sparkline": [98, 97, 95, 92, 90, 88, 85, 84, 83, 81, 79, 77, 75],
        "source": "Dagster Orchestration",
        "owner": "Data Engineering",
        "certified": True,
    },
    {
        "code": "attrition_ytd",
        "name": "Attrition YTD",
        "category": "Workforce",
        "current_value": "8.40",
        "previous_value": "9.20",
        "target_value": "7.00",
        "unit": "%",
        "trend_direction": "down",
        "trend_pct": "-8.70",
        "sparkline": [11.2, 10.8, 10.4, 10.1, 9.8, 9.5, 9.3, 9.2, 9.0, 8.8, 8.7, 8.5, 8.4],
        "source": "Workday (HCM)",
        "owner": "HRBP GCC",
        "certified": True,
    },
]

EARLY_WARNINGS = [
    {
        "code": "ads_revenue_stale",
        "title": "Ads Revenue Feed: 6+ hrs stale",
        "message": "Ads Revenue Feed has not refreshed for 6+ hours. Close Day 10 recon may be impacted. Contact Data Engineering.",
        "severity": "critical",
        "function_code": "REVENUE_ACCT",
    },
    {
        "code": "tax_pipeline_failed",
        "title": "Tax Data Pull pipeline failed",
        "message": "Tax Data Pull failed at 02:14 IST. 3 downstream models blocked. DRI: data-eng@gcc.example",
        "severity": "warning",
        "function_code": "TAX",
    },
    {
        "code": "recon_aging_breach",
        "title": "3 Recon exceptions > 30 days",
        "message": "3 reconciliation exceptions exceed 30-day SLA. CFO review required before period close.",
        "severity": "warning",
        "function_code": None,
    },
]


# ---------------------------------------------------------------------------
# main seeding logic
# ---------------------------------------------------------------------------

def _refuse_in_production() -> None:
    """The seed DELETES existing rows, so it must never run against production by accident."""
    if settings.ENVIRONMENT.lower() == "production":
        raise RuntimeError("Refusing to run the demo seed with ENVIRONMENT=production.")


async def run_seed(conn: asyncpg.Connection | None = None) -> None:
    """Seed the database inside ONE transaction (all-or-nothing).

    If ``conn`` is provided it is used; otherwise a connection is opened from
    ``settings.DATABASE_URL`` (apps/api/.env).
    """
    _refuse_in_production()
    close_conn = conn is None
    if conn is None:
        conn = await asyncpg.connect(settings.asyncpg_dsn)

    try:
        async with conn.transaction():
            await _seed(conn)
    finally:
        if close_conn:
            await conn.close()


async def _seed(conn: asyncpg.Connection) -> None:
    logger.info("🌱 Starting GCC Control Tower seed…")

    # --- USERS (temp: insert without function FKs first) ---
    logger.info("  → Clearing old data…")
    await conn.execute("DELETE FROM audit_logs")
    await conn.execute("DELETE FROM early_warnings")
    await conn.execute("DELETE FROM metrics")
    await conn.execute("DELETE FROM data_pipelines")
    await conn.execute("DELETE FROM reconciliation_exceptions")
    await conn.execute("DELETE FROM close_tasks")
    await conn.execute("DELETE FROM close_stages")
    await conn.execute("DELETE FROM headcount_snapshots")
    # Clear FK before deleting
    await conn.execute("UPDATE users SET function_id = NULL")
    await conn.execute("UPDATE gcc_functions SET head_user_id = NULL")
    await conn.execute("DELETE FROM gcc_functions")
    await conn.execute("DELETE FROM users")

    # Seed users (without function_id yet)
    logger.info("  → Seeding users…")
    from passlib.context import CryptContext
    pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

    user_id_map: dict[str, int] = {}
    for u in USERS:
        hashed = pwd_ctx.hash(u["password"])
        row = await conn.fetchrow(
            """INSERT INTO users (email, full_name, hashed_password, role, is_active, created_at, updated_at)
               VALUES ($1, $2, $3, $4::user_role, true, NOW(), NOW())
               RETURNING id""",
            u["email"], u["full_name"], hashed, u["role"],
        )
        user_id_map[u["email"]] = row["id"]

    # Seed functions
    logger.info("  → Seeding GCC functions…")
    fn_id_map: dict[str, int] = {}
    for fn in FUNCTIONS:
        row = await conn.fetchrow(
            """INSERT INTO gcc_functions (code, name, cost_center, is_active, created_at, updated_at)
               VALUES ($1, $2, $3, true, NOW(), NOW())
               RETURNING id""",
            fn["code"], fn["name"], fn["cost_center"],
        )
        fn_id_map[fn["code"]] = row["id"]

    # Set function_head's function_id & function's head_user_id
    for u in USERS:
        if u.get("function_code"):
            uid, fid = user_id_map[u["email"]], fn_id_map[u["function_code"]]
            await conn.execute("UPDATE users SET function_id = $1 WHERE id = $2", fid, uid)
            await conn.execute("UPDATE gcc_functions SET head_user_id = $1 WHERE id = $2", uid, fid)

    # Seed headcount snapshots
    logger.info("  → Seeding headcount snapshots…")
    for year, month, hc_list in HEADCOUNT_TIMELINE:
        snap_date = date(year, month, 1)
        for i, fn in enumerate(FUNCTIONS):
            fn_id = fn_id_map[fn["code"]]
            await conn.execute(
                """INSERT INTO headcount_snapshots
                   (function_id, snapshot_date, headcount, open_roles, source, created_at)
                   VALUES ($1, $2, $3, $4, $5, NOW())""",
                fn_id, snap_date, hc_list[i], max(0, fn["headcount"] - hc_list[i]), "Illustrative data · Pilot",
            )

    # Seed close stages
    logger.info("  → Seeding close stages…")
    stage_id_map: dict[int, int] = {}
    for i, s in enumerate(CLOSE_STAGES):
        row = await conn.fetchrow(
            """INSERT INTO close_stages
               (period, name, display_order, planned_start, planned_end, actual_start, actual_end,
                completion_pct, status, tasks_total, tasks_complete, at_risk_count, created_at, updated_at)
               VALUES ($1,$2,$3,$4,$5,$6,$7,$8::numeric,$9,$10,$11,$12, NOW(), NOW())
               RETURNING id""",
            "2026-11", s["name"], s["display_order"],
            _date(s["planned_start"]) if s["planned_start"] else None,
            _date(s["planned_end"])   if s["planned_end"]   else None,
            _date(s["actual_start"]) if s["actual_start"]  else None,
            _date(s["actual_end"])   if s.get("actual_end") else None,
            s["completion_pct"], s["status"],
            s["tasks_total"], s["tasks_complete"], s["at_risk_count"],
        )
        stage_id_map[i] = row["id"]

    # Seed recon exceptions
    logger.info("  → Seeding reconciliation exceptions…")
    for exc in RECON_EXCEPTIONS:
        fn_id = fn_id_map[exc["function_code"]]
        await conn.execute(
            """INSERT INTO reconciliation_exceptions
               (function_id, period, account_code, account_name, variance_amount,
                aging_days, status, assignee, created_at, updated_at)
               VALUES ($1,$2,$3,$4,$5::numeric,$6,$7::exception_status,$8, NOW(), NOW())""",
            fn_id, "2026-11", exc["account_code"], exc["account_name"],
            exc["variance"], exc["aging"], exc["status"], exc["assignee"],
        )

    # Seed data pipelines
    logger.info("  → Seeding data pipelines…")
    base_time = _now() - timedelta(hours=2)
    for p in PIPELINES:
        fn_id = fn_id_map.get(p["function_code"]) if p["function_code"] else None
        last_run = base_time if p["status"] != "not_started" else None
        last_success = base_time if p["status"] == "fresh" else None
        err_msg = "Connection timeout after 300s" if p["status"] == "failed" else None
        await conn.execute(
            """INSERT INTO data_pipelines
               (name, code, function_id, source_system, destination, status,
                last_run_at, last_success_at, rows_processed, duration_seconds,
                error_message, sla_hours, is_critical, created_at, updated_at)
               VALUES ($1,$2,$3,$4,$5,$6::pipeline_status,$7,$8,$9,$10,$11,$12::numeric,$13, NOW(), NOW())""",
            p["name"], p["code"], fn_id, p["source"], p["dest"], p["status"],
            last_run, last_success,
            p["rows"] if p["rows"] else None,
            p["duration"] if p["duration"] else None,
            err_msg, str(p["sla_hours"]), p["is_critical"],
        )

    # Seed metrics
    logger.info("  → Seeding metrics…")
    for m in METRICS:
        await conn.execute(
            """INSERT INTO metrics
               (code, name, category, current_value, previous_value, target_value,
                unit, trend_direction, trend_pct, sparkline_data,
                source_system, data_owner, certified, as_of_date, created_at, updated_at)
               VALUES ($1,$2,$3,$4::numeric,$5::numeric,$6::numeric,$7,$8,$9::numeric,
                       $10::jsonb,$11,$12,$13,$14, NOW(), NOW())""",
            m["code"], m["name"], m["category"],
            m["current_value"], m["previous_value"], m["target_value"],
            m["unit"], m["trend_direction"], m["trend_pct"],
            json.dumps(m["sparkline"]),
            m["source"], m["owner"], m["certified"],
            date(2026, 11, 13),
        )

    # Seed early warnings
    logger.info("  → Seeding early warnings…")
    for w in EARLY_WARNINGS:
        fn_id = fn_id_map.get(w["function_code"]) if w.get("function_code") else None
        await conn.execute(
            """INSERT INTO early_warnings (code, title, message, severity, function_id, is_active, created_at)
               VALUES ($1,$2,$3,$4::warning_severity,$5,true, NOW())""",
            w["code"], w["title"], w["message"], w["severity"], fn_id,
        )

    logger.info("✅ Seed complete!")


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
    try:
        asyncio.run(run_seed())
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: seed failed: {exc}", file=sys.stderr)
        sys.exit(1)
