"""
Dagster resources for GCC Control Tower pipeline.
"""
from __future__ import annotations

import os
from dagster import ConfigurableResource, EnvVar


class PostgresResource(ConfigurableResource):
    """PostgreSQL connection resource (pilot: used for health checks)."""
    database_url: str = ""

    def get_url(self) -> str:
        url = self.database_url or os.environ.get("DATABASE_URL", "")
        return url.replace("postgresql+asyncpg://", "postgresql://").replace("postgresql+psycopg2://", "postgresql://")


class DbtResource(ConfigurableResource):
    """dbt CLI resource for running transformations."""
    project_dir: str = "/app/data/dbt"
    profiles_dir: str = "/app/data/dbt"
    target: str = "prod"

    def get_command_prefix(self) -> list[str]:
        return [
            "dbt",
            "--project-dir", self.project_dir,
            "--profiles-dir", self.profiles_dir,
            "--target", self.target,
        ]


# Configured instances
postgres_resource = PostgresResource(
    database_url=os.environ.get("DATABASE_URL", "postgresql://gcc_user:gcc_password@localhost:5432/gcc_control_tower")
)

dbt_resource = DbtResource(
    project_dir=os.environ.get("DBT_PROJECT_DIR", "/app/data/dbt"),
    profiles_dir=os.environ.get("DBT_PROFILES_DIR", "/app/data/dbt"),
    target=os.environ.get("DBT_TARGET", "prod"),
)
