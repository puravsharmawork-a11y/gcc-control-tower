#!/usr/bin/env python3
"""
generate_seed_data.py — Standalone seed data generator for GCC Control Tower.

Standalone script: no FastAPI dependency. Uses psycopg2 directly.
Run this AFTER running Alembic migrations.

Usage:
    cd data/seed_generator
    pip install -r requirements.txt
    export DATABASE_URL="postgresql://gcc_user:gcc_password@localhost:5432/gcc_control_tower"
    python generate_seed_data.py

Or with explicit args:
    python generate_seed_data.py --host localhost --port 5432 \\
        --dbname gcc_control_tower --user gcc_user --password gcc_password

Idempotent: re-running clears and re-inserts all data.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import date, datetime, timezone
from typing import Any
from urllib.parse import urlparse

import psycopg2
import psycopg2.extras
from passlib.context import CryptContext

# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("seed")
UTC = timezone.utc
PWD_CTX = CryptContext(schemes=["bcrypt"], deprecated="auto")
# ---------------------------------------------------------------------------


# ===========================================================================
# SEED DATA (mirrors seed_service.py for standalone use)
# ===========================================================================

USERS = [
    {"email": "leader@gcc.example",  "full_name": "Purav Shah",   "password": "demo123",  "role": "gcc_leader",      "function_code": None},
    {"email": "head@gcc.example",    "full_name": "Ravi Verma",    "password": "demo123",  "role": "function_head",   "function_code": "REVENUE_ACCT"},
    {"email": "hq@gcc.example",      "full_name": "Jane Miller",     "password": "demo123",  "role": "hq_stakeholder",  "function_code": None},
    {"email": "admin@gcc.example",   "full_name": "Admin",     "password": "admin123", "role": "admin",           "function_code": None},
]

FUNCTIONS = [
    {"code": "DATA_ANALYTICS",  "name": "Data & Analytics",   "cost_center": "CC-DA-001", "headcount": 142},
    {"code": "AI_ML",           "name": "AI/ML Engineering",  "cost_center": "CC-AI-002", "headcount": 98},
    {"code": "REVENUE_ACCT",    "name": "Revenue Accounting", "cost_center": "CC-RA-003", "headcount": 156},
    {"code": "TAX",             "name": "Tax",                "cost_center": "CC-TX-004", "headcount": 67},
    {"code": "FINANCE_OPS",     "name": "Finance Operations", "cost_center": "CC-FO-005", "headcount": 134},
    {"code": "MONETIZATION",    "name": "Monetization",       "cost_center": "CC-MN-006", "headcount": 89},
    {"code": "MDM",             "name": "Master Data Mgmt",   "cost_center": "CC-MD-007", "headcount": 78},
    {"code": "BUS_INSIGHTS",    "name": "Business Insights",  "cost_center": "CC-BI-008", "headcount": 83},
]

HEADCOUNT_TIMELINE = [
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
    ("Pre-Close Activities", 1, "2026-11-01", "2026-11-05", "2026-11-01", "2026-11-05", 100.0, "complete",    15, 15, 0),
    ("Journal Entries",      2, "2026-11-06", "2026-11-10", "2026-11-06", None,         87.0, "in_progress", 23, 20, 2),
    ("Intercompany",         3, "2026-11-08", "2026-11-12", "2026-11-08", None,         72.0, "in_progress", 11,  8, 1),
    ("Reconciliation",       4, "2026-11-10", "2026-11-15", "2026-11-10", None,         45.0, "in_progress", 42, 19, 3),
    ("Review & Approval",    5, "2026-11-16", "2026-11-20", None,         None,          0.0, "not_started",  8,  0, 0),
    ("Financial Reporting",  6, "2026-11-21", "2026-11-25", None,         None,          0.0, "not_started",  6,  0, 0),
    ("Close & Archive",      7, "2026-11-26", "2026-11-28", None,         None,          0.0, "not_started",  4,  0, 0),
]

RECON_EXCEPTIONS = [
    ("REVENUE_ACCT", "1200-001", "Accounts Receivable - Google Ads",   245000.00, 15, "open",        "Anjali Patel"),
    ("REVENUE_ACCT", "2100-003", "Deferred Revenue - Cloud",           189500.00,  8, "in_progress", "Rohit Kumar"),
    ("REVENUE_ACCT", "1300-007", "Interco Receivable - EMEA",           92300.00, 22, "escalated",   "Meera Nair"),
    ("FINANCE_OPS",  "5200-012", "Accrued Expenses - Vendor",           67800.00,  5, "in_progress", "Sanjay Gupta"),
    ("TAX",          "2400-001", "GST Input Credit",                    34200.00, 31, "open",        "Deepa Krishnan"),
    ("TAX",          "2400-002", "TDS Payable",                         12700.00, 12, "resolved",    "Pradeep Verma"),
    ("MDM",          "1500-004", "Prepaid Expenses - Software",         28900.00,  7, "in_progress", "Kavitha Rao"),
    ("REVENUE_ACCT", "1200-015", "AR - YouTube Premium",               156000.00, 18, "open",        "Anjali Patel"),
    ("FINANCE_OPS",  "2200-006", "Accounts Payable - Infra",            43500.00,  3, "in_progress", "Suresh Pillai"),
    ("REVENUE_ACCT", "1200-022", "AR - Google Workspace",               78200.00, 10, "open",        "Priya Iyer"),
    ("BUS_INSIGHTS", "6100-003", "Cost Allocation - Shared Services",   22100.00,  6, "in_progress", "Amit Joshi"),
    ("FINANCE_OPS",  "5300-009", "Employee Benefits Accrual",           19800.00,  4, "open",        "Rekha Menon"),
    ("MONETIZATION", "4100-001", "Revenue - In-App Purchases",         134500.00, 14, "open",        "Vinod Nair"),
    ("MONETIZATION", "4100-002", "Revenue - Subscription",              56700.00,  9, "in_progress", "Shalini Rao"),
    ("DATA_ANALYTICS","7200-001","Capex - Data Platform",               89300.00, 20, "open",        "Kiran Patel"),
    ("REVENUE_ACCT", "1200-031", "AR - Maps API",                       45600.00, 11, "in_progress", "Anjali Patel"),
    ("TAX",          "2500-001", "Withholding Tax - US",                23400.00, 16, "open",        "Deepa Krishnan"),
    ("FINANCE_OPS",  "5100-005", "Payroll Clearing",                     7800.00,  2, "resolved",    "Suresh Pillai"),
    ("MDM",          "1600-002", "Fixed Assets - Leasehold",           112000.00, 25, "escalated",   "Kavitha Rao"),
    ("BUS_INSIGHTS", "6200-001", "Mgmt Fee Allocation",                 31200.00,  8, "open",        "Amit Joshi"),
    ("AI_ML",        "7300-001", "R&D Capex - GPU Infra",             267000.00, 30, "escalated",   "Ravi Krishnamurthy"),
    ("AI_ML",        "7300-002", "R&D Opex - Cloud Compute",           98500.00, 13, "open",        "Ravi Krishnamurthy"),
    ("REVENUE_ACCT", "1200-045", "AR - GCP Marketplace",              183400.00, 19, "in_progress", "Rohit Kumar"),
]

PIPELINES = [
    # (code, name, function_code, source, dest, status, sla_hrs, is_critical, rows, duration_s)
    ("hcm_daily_sync",    "HCM Daily Sync",           "FINANCE_OPS",   "Workday",    "gcc_dw",   "fresh",   2.0, True,  847,    142),
    ("erp_je_extract",    "ERP Journal Entry Extract", "REVENUE_ACCT",  "SAP S/4",   "gcc_dw",   "fresh",   1.0, True,  23456,  287),
    ("ads_revenue_feed",  "Ads Revenue Feed",          "REVENUE_ACCT",  "Ads API",   "gcc_dw",   "stale",   4.0, True,  None,   None),
    ("recon_engine",      "Reconciliation Engine",     "REVENUE_ACCT",  "gcc_dw",    "recon_db", "fresh",   6.0, True,  1823,   423),
    ("tax_data_pull",     "Tax Data Pull",             "TAX",           "Oracle Tax","gcc_dw",   "failed",  3.0, False, None,   None),
    ("mdm_entity_sync",   "MDM Entity Sync",           "MDM",           "MDM Hub",   "gcc_dw",   "fresh",   8.0, False, 234,    67),
    ("ml_feature_store",  "ML Feature Store Update",   "AI_ML",         "BQ",        "vertex",   "running", 2.0, True,  None,   None),
    ("bi_datamart",       "BI Data Mart Refresh",      "BUS_INSIGHTS",  "gcc_dw",    "looker",   "fresh",   4.0, False, 15234,  892),
    ("icap_settlement",   "IC AP Settlement Feed",     "FINANCE_OPS",   "SAP",       "gcc_dw",   "stale",   2.0, True,  None,   None),
    ("monetization_rprt", "Monetization Report Feed",  "MONETIZATION",  "BQ",        "gcc_dw",   "fresh",   6.0, False, 5612,   234),
    ("da_analytics_etl",  "Analytics ETL Pipeline",    "DATA_ANALYTICS","Kafka",     "BQ",       "fresh",   1.0, True,  892341, 1203),
    ("close_status_sync", "Close Status Sync",          None,            "SAP",       "gcc_app",  "fresh",   0.5, True,  91,     23),
]

METRICS = [
    # (code, name, category, current, prev, target, unit, trend_dir, trend_pct, sparkline, source, owner, certified)
    ("headcount_total",        "Total Headcount",         "Workforce",     847,  831,  900, "people", "up",   1.92,  [782,795,801,810,816,820,822,827,831,833,835,840,847], "Workday (HCM)",              "HRBP GCC",          True),
    ("open_roles",             "Open Roles",              "Workforce",     53,   61,   30,  "roles",  "down",-13.11, [78,74,70,68,65,63,61,60,59,57,56,54,53],             "Workday (Recruiting)",       "Talent Acquisition",True),
    ("close_progress",         "Nov-26 Close Progress",   "Close",         67,   54,   100, "%",      "up",   24.07, [0,15,28,42,54,60,67],                                "Close Management System",    "Corporate Accounting",True),
    ("recon_exceptions_open",  "Open Recon Exceptions",   "Close",         18,   23,   0,   "items",  "down",-21.74, [31,29,27,26,25,24,23,22,21,20,19,19,18],             "Reconciliation Engine",      "Revenue Accounting",False),
    ("pipeline_health",        "Pipeline Health",         "Data Platform", 75,   83,   98,  "%",      "down", -9.64, [98,97,95,92,90,88,85,84,83,81,79,77,75],             "Dagster Orchestration",      "Data Engineering",  True),
    ("attrition_ytd",          "Attrition YTD",           "Workforce",     8.4,  9.2,  7.0, "%",      "down", -8.70, [11.2,10.8,10.4,10.1,9.8,9.5,9.3,9.2,9.0,8.8,8.7,8.5,8.4],"Workday (HCM)",     "HRBP GCC",          True),
]

EARLY_WARNINGS = [
    ("ads_revenue_stale", "Ads Revenue Feed: 6+ hrs stale",
     "Ads Revenue Feed has not refreshed for 6+ hours. Close Day 10 recon may be impacted. Contact Data Engineering.",
     "critical", "REVENUE_ACCT"),
    ("tax_pipeline_failed", "Tax Data Pull pipeline failed",
     "Tax Data Pull failed at 02:14 IST. 3 downstream models blocked. DRI: data-eng@gcc.example",
     "warning", "TAX"),
    ("recon_aging_breach", "3 Recon exceptions > 30 days",
     "3 reconciliation exceptions exceed 30-day SLA. CFO review required before period close.",
     "warning", None),
]


# ===========================================================================
# DB operations
# ===========================================================================

def get_connection(args: argparse.Namespace) -> "psycopg2.connection":
    """Return a psycopg2 connection from args or DATABASE_URL env var."""
    database_url = args.database_url or os.environ.get("DATABASE_URL", "")
    if database_url:
        # Strip asyncpg driver prefix if present
        url = database_url.replace("postgresql+asyncpg://", "postgresql://")
        return psycopg2.connect(url)

    return psycopg2.connect(
        host=args.host,
        port=args.port,
        dbname=args.dbname,
        user=args.user,
        password=args.password,
    )


def seed(conn: "psycopg2.connection") -> None:
    cur = conn.cursor()

    # ------------------------------------------------------------------
    log.info("Clearing existing data…")
    # ------------------------------------------------------------------
    for tbl in [
        "audit_logs", "early_warnings", "metrics", "data_pipelines",
        "reconciliation_exceptions", "close_tasks", "close_stages",
        "headcount_snapshots",
    ]:
        cur.execute(f"DELETE FROM {tbl}")

    cur.execute("UPDATE users SET function_id = NULL")
    cur.execute("UPDATE gcc_functions SET head_user_id = NULL")
    cur.execute("DELETE FROM gcc_functions")
    cur.execute("DELETE FROM users")
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding users (%d)…", len(USERS))
    # ------------------------------------------------------------------
    user_ids: dict[str, int] = {}
    for u in USERS:
        hashed = PWD_CTX.hash(u["password"])
        cur.execute(
            """INSERT INTO users (email, full_name, hashed_password, role, is_active, created_at, updated_at)
               VALUES (%s, %s, %s, %s::user_role, true, NOW(), NOW()) RETURNING id""",
            (u["email"], u["full_name"], hashed, u["role"]),
        )
        user_ids[u["email"]] = cur.fetchone()[0]  # type: ignore[index]

    # ------------------------------------------------------------------
    log.info("Seeding GCC functions (%d)…", len(FUNCTIONS))
    # ------------------------------------------------------------------
    fn_ids: dict[str, int] = {}
    for fn in FUNCTIONS:
        cur.execute(
            """INSERT INTO gcc_functions (code, name, cost_center, is_active, created_at, updated_at)
               VALUES (%s, %s, %s, true, NOW(), NOW()) RETURNING id""",
            (fn["code"], fn["name"], fn["cost_center"]),
        )
        fn_ids[fn["code"]] = cur.fetchone()[0]  # type: ignore[index]

    # Link each user that has a function_code to that function (and make them its head)
    for u in USERS:
        if u["function_code"]:
            uid, fid = user_ids[u["email"]], fn_ids[u["function_code"]]
            cur.execute("UPDATE users SET function_id = %s WHERE id = %s", (fid, uid))
            cur.execute("UPDATE gcc_functions SET head_user_id = %s WHERE id = %s", (uid, fid))
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding headcount snapshots (%d months × %d functions)…",
             len(HEADCOUNT_TIMELINE), len(FUNCTIONS))
    # ------------------------------------------------------------------
    hc_rows = []
    for year, month, hc_list in HEADCOUNT_TIMELINE:
        snap_date = date(year, month, 1)
        for i, fn in enumerate(FUNCTIONS):
            open_roles = max(0, fn["headcount"] - hc_list[i])
            hc_rows.append((fn_ids[fn["code"]], snap_date, hc_list[i], open_roles,
                            "Illustrative data · Pilot"))
    psycopg2.extras.execute_values(
        cur,
        """INSERT INTO headcount_snapshots (function_id, snapshot_date, headcount, open_roles, source, created_at)
           VALUES %s""",
        hc_rows,
        template="(%s, %s, %s, %s, %s, NOW())",
    )
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding close stages…")
    # ------------------------------------------------------------------
    stage_ids: list[int] = []
    for s in CLOSE_STAGES:
        name, order, ps, pe, as_, ae, pct, status, tt, tc, atr = s
        cur.execute(
            """INSERT INTO close_stages
               (period, name, display_order, planned_start, planned_end, actual_start, actual_end,
                completion_pct, status, tasks_total, tasks_complete, at_risk_count, created_at, updated_at)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s, NOW(), NOW()) RETURNING id""",
            ("2026-11", name, order,
             date.fromisoformat(ps), date.fromisoformat(pe),
             date.fromisoformat(as_) if as_ else None,
             date.fromisoformat(ae) if ae else None,
             pct, status, tt, tc, atr),
        )
        stage_ids.append(cur.fetchone()[0])  # type: ignore[index]
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding reconciliation exceptions (%d)…", len(RECON_EXCEPTIONS))
    # ------------------------------------------------------------------
    for fn_code, acct_code, acct_name, variance, aging, status, assignee in RECON_EXCEPTIONS:
        cur.execute(
            """INSERT INTO reconciliation_exceptions
               (function_id, period, account_code, account_name, variance_amount,
                aging_days, status, assignee, created_at, updated_at)
               VALUES (%s, %s, %s, %s, %s, %s, %s::exception_status, %s, NOW(), NOW())""",
            (fn_ids[fn_code], "2026-11", acct_code, acct_name,
             variance, aging, status, assignee),
        )
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding data pipelines (%d)…", len(PIPELINES))
    # ------------------------------------------------------------------
    from datetime import timedelta
    base_time = datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=2)
    for code, name, fn_code, source, dest, status, sla, critical, rows, dur in PIPELINES:
        fn_id = fn_ids.get(fn_code) if fn_code else None
        last_run = base_time if status != "not_started" else None
        last_ok = base_time if status == "fresh" else None
        err = "Connection timeout after 300s" if status == "failed" else None
        cur.execute(
            """INSERT INTO data_pipelines
               (name, code, function_id, source_system, destination, status,
                last_run_at, last_success_at, rows_processed, duration_seconds,
                error_message, sla_hours, is_critical, created_at, updated_at)
               VALUES (%s,%s,%s,%s,%s,%s::pipeline_status,%s,%s,%s,%s,%s,%s,%s, NOW(), NOW())""",
            (name, code, fn_id, source, dest, status,
             last_run, last_ok, rows, dur, err, sla, critical),
        )
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding metrics (%d)…", len(METRICS))
    # ------------------------------------------------------------------
    for code, name, cat, curr, prev, tgt, unit, tdir, tpct, sparkline, src, owner, cert in METRICS:
        cur.execute(
            """INSERT INTO metrics
               (code, name, category, current_value, previous_value, target_value,
                unit, trend_direction, trend_pct, sparkline_data,
                source_system, data_owner, certified, as_of_date, created_at, updated_at)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s, NOW(), NOW())""",
            (code, name, cat, curr, prev, tgt, unit, tdir, tpct,
             json.dumps(sparkline), src, owner, cert, date(2026, 11, 13)),
        )
    conn.commit()

    # ------------------------------------------------------------------
    log.info("Seeding early warnings (%d)…", len(EARLY_WARNINGS))
    # ------------------------------------------------------------------
    for code, title, message, severity, fn_code in EARLY_WARNINGS:
        fn_id = fn_ids.get(fn_code) if fn_code else None
        cur.execute(
            """INSERT INTO early_warnings (code, title, message, severity, function_id, is_active, created_at)
               VALUES (%s, %s, %s, %s::warning_severity, %s, true, NOW())""",
            (code, title, message, severity, fn_id),
        )
    conn.commit()

    cur.close()
    log.info("✅  Seed complete!")
    log.info("   Users: %d", len(USERS))
    log.info("   Functions: %d", len(FUNCTIONS))
    log.info("   Headcount rows: %d", len(hc_rows))
    log.info("   Recon exceptions: %d", len(RECON_EXCEPTIONS))
    log.info("   Pipelines: %d", len(PIPELINES))
    log.info("   Metrics: %d", len(METRICS))
    log.info("")
    log.info("Demo credentials:")
    log.info("   leader@gcc.example / demo123   (GCC Leader)")
    log.info("   head@gcc.example   / demo123   (Function Head — Data & Analytics)")
    log.info("   hq@gcc.example     / demo123   (HQ Stakeholder)")
    log.info("   admin@gcc.example  / admin123  (Admin)")


# ===========================================================================
# CLI
# ===========================================================================

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="GCC Control Tower — seed data generator")
    p.add_argument("--database-url", default="", help="Full PostgreSQL URL (overrides individual params)")
    p.add_argument("--host",     default="localhost", help="DB host (default: localhost)")
    p.add_argument("--port",     default=5432, type=int, help="DB port (default: 5432)")
    p.add_argument("--dbname",   default="gcc_control_tower", help="Database name")
    p.add_argument("--user",     default="gcc_user", help="DB user")
    p.add_argument("--password", default="", help="DB password (or set DB_PASSWORD env)")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    # Allow password from env var
    if not args.password and not args.database_url:
        args.password = os.environ.get("DB_PASSWORD", "")

    log.info("GCC Control Tower — Seed Data Generator")
    log.info("Connecting to database…")

    try:
        conn = get_connection(args)
        conn.autocommit = False
        log.info("Connected!")
    except Exception as exc:
        log.error("Failed to connect: %s", exc)
        log.error("Make sure PostgreSQL is running and migrations have been applied (make migrate).")
        sys.exit(1)

    try:
        seed(conn)
    except Exception as exc:
        conn.rollback()
        log.error("Seed failed: %s", exc)
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
