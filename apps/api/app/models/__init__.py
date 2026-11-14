"""Import every model here so ``Base.metadata`` knows about all tables.

Alembic (``alembic/env.py``) and the application both do ``from app.models
import Base``; anything not imported below would be invisible to them.
"""
from app.models.audit import AuditLog
from app.models.base import Base
from app.models.close_task import CloseStage, CloseTask
from app.models.metric import EarlyWarning, Metric, WarningSeverity
from app.models.pipeline import DataPipeline, PipelineStatus
from app.models.reconciliation import ExceptionStatus, ReconciliationException
from app.models.user import User, UserRole
from app.models.workforce import GCCFunction, HeadcountSnapshot

__all__ = [
    "AuditLog",
    "Base",
    "CloseStage",
    "CloseTask",
    "DataPipeline",
    "EarlyWarning",
    "ExceptionStatus",
    "GCCFunction",
    "HeadcountSnapshot",
    "Metric",
    "PipelineStatus",
    "ReconciliationException",
    "User",
    "UserRole",
    "WarningSeverity",
]
