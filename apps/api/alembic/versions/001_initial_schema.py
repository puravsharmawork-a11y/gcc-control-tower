"""001_initial_schema

Create all GCC Control Tower tables from scratch.

Revision ID: 001
Revises: 
Create Date: 2026-11-13 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Enum types. create_type=False: they are created explicitly in upgrade().
user_role = postgresql.ENUM(
    "gcc_leader", "function_head", "hq_stakeholder", "admin",
    name="user_role", create_type=False,
)
pipeline_status = postgresql.ENUM(
    "fresh", "stale", "failed", "running",
    name="pipeline_status", create_type=False,
)
exception_status = postgresql.ENUM(
    "open", "in_progress", "resolved", "escalated",
    name="exception_status", create_type=False,
)
warning_severity = postgresql.ENUM(
    "info", "warning", "critical",
    name="warning_severity", create_type=False,
)


def upgrade() -> None:
    # ------------------------------------------------------------------ #
    # ENUMS                                                                #
    # Created once, explicitly.  The columns below reference them with      #
    # create_type=False so create_table() does not try to create them again #
    # (that double-create was the "type already exists" failure).           #
    # ------------------------------------------------------------------ #
    bind = op.get_bind()
    for enum_type in (user_role, pipeline_status, exception_status, warning_severity):
        enum_type.create(bind, checkfirst=True)

    # ------------------------------------------------------------------ #
    # USERS                                                                #
    # ------------------------------------------------------------------ #
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True, index=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", user_role, nullable=False, server_default="hq_stakeholder"),
        sa.Column("function_id", sa.Integer, nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )

    # ------------------------------------------------------------------ #
    # GCC FUNCTIONS                                                        #
    # ------------------------------------------------------------------ #
    op.create_table(
        "gcc_functions",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(50), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("head_user_id", sa.Integer, nullable=True),
        sa.Column("cost_center", sa.String(50), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )

    # ------------------------------------------------------------------ #
    # HEADCOUNT SNAPSHOTS                                                  #
    # ------------------------------------------------------------------ #
    op.create_table(
        "headcount_snapshots",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("function_id", sa.Integer, sa.ForeignKey("gcc_functions.id"), nullable=False),
        sa.Column("snapshot_date", sa.Date, nullable=False),
        sa.Column("headcount", sa.Integer, nullable=False),
        sa.Column("open_roles", sa.Integer, nullable=False, server_default="0"),
        sa.Column("attrition_ytd", sa.Numeric(5, 2), nullable=True),
        sa.Column("avg_tenure_months", sa.Numeric(6, 1), nullable=True),
        sa.Column("source", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("function_id", "snapshot_date", name="uq_headcount_function_date"),
    )
    op.create_index("ix_headcount_function_date", "headcount_snapshots",
                    ["function_id", "snapshot_date"])

    # ------------------------------------------------------------------ #
    # CLOSE STAGES                                                         #
    # ------------------------------------------------------------------ #
    op.create_table(
        "close_stages",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("period", sa.String(20), nullable=False),          # e.g. "2026-11"
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("display_order", sa.Integer, nullable=False, server_default="0"),
        sa.Column("planned_start", sa.Date, nullable=True),
        sa.Column("planned_end", sa.Date, nullable=True),
        sa.Column("actual_start", sa.Date, nullable=True),
        sa.Column("actual_end", sa.Date, nullable=True),
        sa.Column("completion_pct", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("status", sa.String(30), nullable=False, server_default="not_started"),
        sa.Column("tasks_total", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_complete", sa.Integer, nullable=False, server_default="0"),
        sa.Column("at_risk_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )

    # ------------------------------------------------------------------ #
    # CLOSE TASKS                                                          #
    # ------------------------------------------------------------------ #
    op.create_table(
        "close_tasks",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("stage_id", sa.Integer, sa.ForeignKey("close_stages.id"), nullable=False),
        sa.Column("function_id", sa.Integer, sa.ForeignKey("gcc_functions.id"), nullable=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("owner", sa.String(255), nullable=True),
        sa.Column("due_date", sa.Date, nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="not_started"),
        sa.Column("is_at_risk", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("blocker_note", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_close_tasks_stage", "close_tasks", ["stage_id"])
    op.create_index("ix_close_tasks_function", "close_tasks", ["function_id"])

    # ------------------------------------------------------------------ #
    # RECONCILIATION EXCEPTIONS                                            #
    # ------------------------------------------------------------------ #
    op.create_table(
        "reconciliation_exceptions",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("function_id", sa.Integer, sa.ForeignKey("gcc_functions.id"), nullable=False),
        sa.Column("period", sa.String(20), nullable=False),
        sa.Column("account_code", sa.String(50), nullable=False),
        sa.Column("account_name", sa.String(255), nullable=False),
        sa.Column("variance_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("variance_currency", sa.String(10), nullable=False, server_default="USD"),
        sa.Column("aging_days", sa.Integer, nullable=False, server_default="0"),
        sa.Column("status", exception_status, nullable=False, server_default="open"),
        sa.Column("assignee", sa.String(255), nullable=True),
        sa.Column("root_cause", sa.Text, nullable=True),
        sa.Column("resolution_note", sa.Text, nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_recon_function_period", "reconciliation_exceptions",
                    ["function_id", "period"])
    op.create_index("ix_recon_status", "reconciliation_exceptions", ["status"])

    # ------------------------------------------------------------------ #
    # DATA PIPELINES                                                       #
    # ------------------------------------------------------------------ #
    op.create_table(
        "data_pipelines",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(100), nullable=False, unique=True),
        sa.Column("function_id", sa.Integer, sa.ForeignKey("gcc_functions.id"), nullable=True),
        sa.Column("source_system", sa.String(100), nullable=True),
        sa.Column("destination", sa.String(100), nullable=True),
        sa.Column("schedule_cron", sa.String(50), nullable=True),
        sa.Column("status", pipeline_status, nullable=False, server_default="fresh"),
        sa.Column("last_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_success_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rows_processed", sa.Integer, nullable=True),
        sa.Column("duration_seconds", sa.Integer, nullable=True),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("sla_hours", sa.Numeric(5, 1), nullable=True),
        sa.Column("is_critical", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )

    # ------------------------------------------------------------------ #
    # METRICS                                                              #
    # ------------------------------------------------------------------ #
    op.create_table(
        "metrics",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(100), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("function_id", sa.Integer, sa.ForeignKey("gcc_functions.id"), nullable=True),
        sa.Column("current_value", sa.Numeric(20, 4), nullable=True),
        sa.Column("previous_value", sa.Numeric(20, 4), nullable=True),
        sa.Column("target_value", sa.Numeric(20, 4), nullable=True),
        sa.Column("unit", sa.String(50), nullable=True),
        sa.Column("trend_direction", sa.String(10), nullable=True),
        sa.Column("trend_pct", sa.Numeric(10, 4), nullable=True),
        sa.Column("sparkline_data", postgresql.JSONB, nullable=True),
        sa.Column("source_system", sa.String(100), nullable=True),
        sa.Column("data_owner", sa.String(255), nullable=True),
        sa.Column("certified", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("last_certified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("as_of_date", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )

    # ------------------------------------------------------------------ #
    # EARLY WARNINGS                                                       #
    # ------------------------------------------------------------------ #
    op.create_table(
        "early_warnings",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(100), nullable=False, unique=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("message", sa.Text, nullable=False),
        sa.Column("severity", warning_severity, nullable=False, server_default="info"),
        sa.Column("function_id", sa.Integer, sa.ForeignKey("gcc_functions.id"), nullable=True),
        sa.Column("metric_code", sa.String(100), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("acknowledged_by", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
    )

    # ------------------------------------------------------------------ #
    # AUDIT LOGS                                                           #
    # ------------------------------------------------------------------ #
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("resource_type", sa.String(100), nullable=True),
        sa.Column("resource_id", sa.String(100), nullable=True),
        sa.Column("details", postgresql.JSONB, nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("user_agent", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_audit_logs_user", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_created", "audit_logs", ["created_at"])

    # ------------------------------------------------------------------ #
    # FOREIGN KEY BACK-REFERENCES (deferred to avoid circular deps)        #
    # ------------------------------------------------------------------ #
    op.create_foreign_key(
        "fk_users_function_id", "users", "gcc_functions",
        ["function_id"], ["id"]
    )
    op.create_foreign_key(
        "fk_functions_head_user", "gcc_functions", "users",
        ["head_user_id"], ["id"]
    )


def downgrade() -> None:
    # Drop FKs first
    op.drop_constraint("fk_functions_head_user", "gcc_functions", type_="foreignkey")
    op.drop_constraint("fk_users_function_id", "users", type_="foreignkey")

    # Drop tables in reverse dependency order
    op.drop_table("audit_logs")
    op.drop_table("early_warnings")
    op.drop_table("metrics")
    op.drop_table("data_pipelines")
    op.drop_table("reconciliation_exceptions")
    op.drop_table("close_tasks")
    op.drop_table("close_stages")
    op.drop_table("headcount_snapshots")
    op.drop_table("gcc_functions")
    op.drop_table("users")

    # Drop enums
    bind = op.get_bind()
    for enum_type in (warning_severity, exception_status, pipeline_status, user_role):
        enum_type.drop(bind, checkfirst=True)
