"""
GCC Control Tower — Dagster data pipeline package.

Orchestrates:
  1. Raw data ingestion (Workday HCM, SAP S/4, Recon Engine)
  2. dbt transformation (staging → marts)
  3. Pipeline health monitoring
  4. Close status sync

Schedule: daily at 06:00 IST (00:30 UTC)
"""
from dagster import Definitions, load_assets_from_package_module

from gcc_pipeline import assets
from gcc_pipeline.resources.postgres_resource import postgres_resource, dbt_resource
from gcc_pipeline.schedules.daily_refresh import daily_refresh_schedule, close_refresh_schedule

# Load all assets from the assets sub-package
all_assets = load_assets_from_package_module(assets)

defs = Definitions(
    assets=all_assets,
    resources={
        "postgres": postgres_resource,
        "dbt": dbt_resource,
    },
    schedules=[
        daily_refresh_schedule,
        close_refresh_schedule,
    ],
)
