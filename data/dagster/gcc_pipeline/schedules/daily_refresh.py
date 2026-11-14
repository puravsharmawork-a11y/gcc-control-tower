"""
Dagster schedules for GCC Control Tower.

Schedules:
  1. daily_refresh_schedule — 06:00 IST (00:30 UTC) every day
     Runs: raw ingestion → dbt staging → dbt marts → health check
  2. close_refresh_schedule — every 2 hours during active close period (Nov 1-30)
     Runs: close status sync only
"""
from dagster import (
    AssetSelection,
    DefaultScheduleStatus,
    ScheduleDefinition,
    define_asset_job,
)

# Full daily pipeline job
daily_pipeline_job = define_asset_job(
    name="daily_gcc_pipeline",
    selection=AssetSelection.all(),
    description="Full GCC Control Tower daily data pipeline: ingest → transform → health check",
    tags={"pipeline": "daily", "owner": "data-engineering"},
)

# Close-only refresh (faster, runs more frequently during close)
close_refresh_job = define_asset_job(
    name="close_refresh_pipeline",
    selection=AssetSelection.groups("raw_ingestion") | AssetSelection.groups("monitoring"),
    description="Close status refresh — runs every 2h during active close period",
    tags={"pipeline": "close_refresh"},
)

# ---------------------------------------------------------------------------
# Schedule 1: Daily 06:00 IST = 00:30 UTC
# ---------------------------------------------------------------------------
daily_refresh_schedule = ScheduleDefinition(
    job=daily_pipeline_job,
    cron_schedule="30 0 * * *",    # 00:30 UTC = 06:00 IST
    name="daily_gcc_refresh",
    description="Daily GCC Control Tower full pipeline refresh at 06:00 IST",
    execution_timezone="UTC",
    default_status=DefaultScheduleStatus.RUNNING,
)

# ---------------------------------------------------------------------------
# Schedule 2: Every 2h during close period (Nov 1-30, 05:00-22:00 IST)
#             = 23:30-16:30 UTC previous day
# ---------------------------------------------------------------------------
close_refresh_schedule = ScheduleDefinition(
    job=close_refresh_job,
    cron_schedule="0 */2 * * *",   # Every 2 hours
    name="close_period_refresh",
    description="Close period 2-hourly refresh — activate during month-end close",
    execution_timezone="UTC",
    # Leave STOPPED by default; activate during close window
    default_status=DefaultScheduleStatus.STOPPED,
)
