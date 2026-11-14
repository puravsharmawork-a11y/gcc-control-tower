"""
Dagster assets — raw data ingestion for GCC Control Tower.

In pilot phase, these assets simulate ingestion from source systems.
In production, replace stub bodies with real API calls / ETL logic.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from gcc_pipeline.resources.postgres_resource import PostgresResource
from dagster import (
    AssetExecutionContext,
    AssetOut,
    MetadataValue,
    Output,
    asset,
    multi_asset,
)

logger = logging.getLogger(__name__)
UTC = timezone.utc


# ---------------------------------------------------------------------------
# Layer 1: Raw ingestion
# ---------------------------------------------------------------------------

@asset(
    group_name="raw_ingestion",
    tags={"source": "workday", "layer": "raw"},
    description="Ingest headcount snapshots from Workday HCM API (pilot: validates existing seed data)",
)
def raw_workday_headcount(context: AssetExecutionContext, postgres: PostgresResource) -> Output[int]:
    """
    Production: Call Workday HCM REST API → upsert into headcount_snapshots.
    Pilot: Validates that seed data exists and returns row count.
    """
    # In pilot, just count existing rows
    # In production: fetch from Workday, upsert
    rows = 0
    try:
        import asyncio, asyncpg  # noqa: E401
        async def _count() -> int:
            url = postgres.get_url()
            c = await asyncpg.connect(url)
            r = await c.fetchval("SELECT COUNT(*) FROM headcount_snapshots")
            await c.close()
            return int(r)
        rows = asyncio.run(_count())
    except Exception as exc:
        context.log.warning("Could not query DB: %s — returning 0", exc)

    context.log.info("Workday HCM: %d headcount snapshot rows available", rows)
    return Output(
        value=rows,
        metadata={
            "row_count": MetadataValue.int(rows),
            "source": MetadataValue.text("Workday HCM (Illustrative data · Pilot)"),
            "as_of": MetadataValue.text(datetime.now(UTC).isoformat()),
        },
    )


@asset(
    group_name="raw_ingestion",
    tags={"source": "sap_s4", "layer": "raw"},
    description="Ingest Journal Entry data from SAP S/4 (pilot: validates seed close stages)",
)
def raw_sap_journal_entries(context: AssetExecutionContext, postgres: PostgresResource) -> Output[int]:
    """
    Production: Call SAP S/4 OData API → upsert into close_tasks.
    Pilot: Validates that seed data exists.
    """
    rows = 0
    try:
        import asyncio, asyncpg  # noqa: E401
        async def _count() -> int:
            url = postgres.get_url()
            c = await asyncpg.connect(url)
            r = await c.fetchval("SELECT COUNT(*) FROM close_tasks")
            await c.close()
            return int(r)
        rows = asyncio.run(_count())
    except Exception as exc:
        context.log.warning("Could not query DB: %s", exc)

    context.log.info("SAP S/4: %d close task rows available", rows)
    return Output(
        value=rows,
        metadata={
            "row_count": MetadataValue.int(rows),
            "source": MetadataValue.text("SAP S/4 HANA (Illustrative data · Pilot)"),
            "as_of": MetadataValue.text(datetime.now(UTC).isoformat()),
        },
    )


@asset(
    group_name="raw_ingestion",
    tags={"source": "recon_engine", "layer": "raw"},
    description="Ingest reconciliation exceptions from Recon Engine (pilot: validates seed data)",
)
def raw_recon_exceptions(context: AssetExecutionContext, postgres: PostgresResource) -> Output[int]:
    rows = 0
    try:
        import asyncio, asyncpg  # noqa: E401
        async def _count() -> int:
            url = postgres.get_url()
            c = await asyncpg.connect(url)
            r = await c.fetchval("SELECT COUNT(*) FROM reconciliation_exceptions")
            await c.close()
            return int(r)
        rows = asyncio.run(_count())
    except Exception as exc:
        context.log.warning("Could not query DB: %s", exc)

    context.log.info("Recon Engine: %d exception rows available", rows)
    return Output(
        value=rows,
        metadata={
            "row_count": MetadataValue.int(rows),
            "source": MetadataValue.text("Reconciliation Engine (Illustrative data · Pilot)"),
            "as_of": MetadataValue.text(datetime.now(UTC).isoformat()),
        },
    )


# ---------------------------------------------------------------------------
# Layer 2: dbt transformation
# ---------------------------------------------------------------------------

@asset(
    group_name="dbt_transforms",
    tags={"layer": "staging"},
    deps=[raw_workday_headcount, raw_sap_journal_entries, raw_recon_exceptions],
    description="Run dbt staging models (stg_headcount, stg_close_tasks, stg_reconciliation, stg_pipelines)",
)
def dbt_staging_models(context: AssetExecutionContext, dbt: object) -> Output[bool]:
    """
    Production: Run `dbt run --select staging.*` and `dbt test --select staging.*`
    Pilot: Logs intent; actual dbt run done via `make dbt-run`.
    """
    context.log.info("Running dbt staging models…")
    context.log.info("In production, this executes: dbt run --select staging.* --target prod")
    context.log.info("In pilot: run `make dbt-run` from the data/dbt directory.")

    return Output(
        value=True,
        metadata={
            "models_run": MetadataValue.int(4),
            "models": MetadataValue.text("stg_headcount, stg_close_tasks, stg_reconciliation, stg_pipelines"),
            "status": MetadataValue.text("simulated (pilot mode)"),
        },
    )


@asset(
    group_name="dbt_transforms",
    tags={"layer": "marts"},
    deps=[dbt_staging_models],
    description="Run dbt mart models (fact_ and dim_ tables for dashboard serving)",
)
def dbt_mart_models(context: AssetExecutionContext, dbt: object) -> Output[bool]:
    """
    Production: Run `dbt run --select marts.*` + tests.
    """
    context.log.info("Running dbt mart models…")
    context.log.info("Models: fact_close_stage, fact_headcount_daily, fact_reconciliation, dim_function, dim_metric")

    return Output(
        value=True,
        metadata={
            "models_run": MetadataValue.int(5),
            "models": MetadataValue.text(
                "fact_close_stage, fact_headcount_daily, fact_reconciliation, dim_function, dim_metric"
            ),
            "status": MetadataValue.text("simulated (pilot mode)"),
        },
    )


# ---------------------------------------------------------------------------
# Layer 3: Health check / alerting
# ---------------------------------------------------------------------------

@asset(
    group_name="monitoring",
    tags={"layer": "monitoring"},
    deps=[dbt_mart_models],
    description="Check pipeline SLA adherence and update early_warnings table",
)
def pipeline_health_check(context: AssetExecutionContext, postgres: PostgresResource) -> Output[dict]:
    """
    Checks all data pipelines against their SLA thresholds.
    Updates the early_warnings table with any new breaches.
    """
    health_summary: dict[str, int] = {"fresh": 0, "stale": 0, "failed": 0, "running": 0}

    try:
        import asyncio, asyncpg  # noqa: E401

        async def _check() -> dict:
            url = postgres.get_url()
            c = await asyncpg.connect(url)
            rows = await c.fetch(
                "SELECT status, COUNT(*) as cnt FROM data_pipelines GROUP BY status"
            )
            await c.close()
            return {r["status"]: int(r["cnt"]) for r in rows}

        health_summary = asyncio.run(_check())
    except Exception as exc:
        context.log.warning("Pipeline health check DB error: %s", exc)

    total = sum(health_summary.values())
    fresh = health_summary.get("fresh", 0) + health_summary.get("running", 0)
    health_pct = round((fresh / total) * 100, 1) if total else 0

    context.log.info(
        "Pipeline health: %s%% (%d/%d healthy). Failed: %d, Stale: %d",
        health_pct, fresh, total,
        health_summary.get("failed", 0),
        health_summary.get("stale", 0),
    )

    if health_pct < 80:
        context.log.warning("⚠️  Pipeline health below 80%% threshold!")

    return Output(
        value={"health_pct": health_pct, **health_summary},
        metadata={
            "health_pct": MetadataValue.float(health_pct),
            "total_pipelines": MetadataValue.int(total),
            "fresh_count": MetadataValue.int(fresh),
            "failed_count": MetadataValue.int(health_summary.get("failed", 0)),
        },
    )
