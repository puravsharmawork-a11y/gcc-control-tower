"""Data pipelines router."""
from __future__ import annotations
from typing import Annotated
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.routers.auth import get_current_user, UserRead

router = APIRouter()

class PipelineStatus(BaseModel):
    id: str; name: str; source_system: str; status: str
    last_run_at: str; next_run_at: str; last_run_duration_ms: int
    owner: str; affects_metrics: list[str]

PIPELINES = [
    PipelineStatus(id='p1',  name='HRIS Daily Sync',         source_system='Workday',    status='stale',  last_run_at='2026-11-12T18:04:00Z', next_run_at='2026-11-14T06:00:00Z', last_run_duration_ms=142000, owner='Data Platform', affects_metrics=['headcount_total','attrition_rate']),
    PipelineStatus(id='p2',  name='ERP GL Extract',          source_system='Oracle',     status='fresh',  last_run_at='2026-11-13T06:12:00Z', next_run_at='2026-11-14T06:00:00Z', last_run_duration_ms=384000, owner='Finance Ops',   affects_metrics=['cost_per_fte','close_progress']),
    PipelineStatus(id='p3',  name='Close Task Tracker',      source_system='Internal',   status='fresh',  last_run_at='2026-11-13T08:00:00Z', next_run_at='2026-11-13T09:00:00Z', last_run_duration_ms=28000,  owner='Finance Ops',   affects_metrics=['close_progress']),
    PipelineStatus(id='p4',  name='Jira Work Items',         source_system='Jira Cloud', status='fresh',  last_run_at='2026-11-13T07:30:00Z', next_run_at='2026-11-13T13:30:00Z', last_run_duration_ms=61000,  owner='Data Platform', affects_metrics=['work_moved_hq']),
    PipelineStatus(id='p5',  name='Recon Exception Export',  source_system='Oracle',     status='fresh',  last_run_at='2026-11-13T07:00:00Z', next_run_at='2026-11-14T07:00:00Z', last_run_duration_ms=94000,  owner='Finance Ops',   affects_metrics=['close_progress']),
    PipelineStatus(id='p6',  name='Tax Filing Deadlines',    source_system='Tax Dept',   status='fresh',  last_run_at='2026-11-13T06:00:00Z', next_run_at='2026-11-14T06:00:00Z', last_run_duration_ms=18000,  owner='Tax',           affects_metrics=[]),
    PipelineStatus(id='p7',  name='Payroll Data Feed',       source_system='ADP',        status='fresh',  last_run_at='2026-11-13T05:45:00Z', next_run_at='2026-11-14T05:45:00Z', last_run_duration_ms=220000, owner='HR Partner',    affects_metrics=['cost_per_fte']),
    PipelineStatus(id='p8',  name='Subscription Metrics',    source_system='Salesforce', status='fresh',  last_run_at='2026-11-13T06:30:00Z', next_run_at='2026-11-13T12:30:00Z', last_run_duration_ms=115000, owner='Monetization',  affects_metrics=['work_moved_hq']),
    PipelineStatus(id='p9',  name='MDM Master Data Sync',    source_system='Internal',   status='stale',  last_run_at='2026-11-11T22:00:00Z', next_run_at='2026-11-14T06:00:00Z', last_run_duration_ms=450000, owner='MDM',           affects_metrics=[]),
    PipelineStatus(id='p10', name='BI Platform Usage Stats', source_system='Tableau',    status='failed', last_run_at='2026-11-12T06:00:00Z', next_run_at='2026-11-13T06:00:00Z', last_run_duration_ms=0,      owner='Data Platform', affects_metrics=[]),
    PipelineStatus(id='p11', name='AI/ML Experiment Logs',   source_system='MLflow',     status='fresh',  last_run_at='2026-11-13T04:00:00Z', next_run_at='2026-11-13T16:00:00Z', last_run_duration_ms=72000,  owner='AI/ML',         affects_metrics=[]),
    PipelineStatus(id='p12', name='Vendor Invoice Pipeline', source_system='Oracle',     status='failed', last_run_at='2026-11-11T18:00:00Z', next_run_at='2026-11-13T18:00:00Z', last_run_duration_ms=0,      owner='Finance Ops',   affects_metrics=['cost_per_fte']),
]

@router.get("/", response_model=list[PipelineStatus])
async def list_pipelines(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return PIPELINES

@router.get("/summary")
async def pipeline_summary(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return {
        "total": len(PIPELINES),
        "fresh": sum(1 for p in PIPELINES if p.status == 'fresh'),
        "stale": sum(1 for p in PIPELINES if p.status == 'stale'),
        "failed": sum(1 for p in PIPELINES if p.status == 'failed'),
        "running": sum(1 for p in PIPELINES if p.status == 'running'),
    }
