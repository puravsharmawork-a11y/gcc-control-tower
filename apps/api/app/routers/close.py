"""Finance close router."""
from __future__ import annotations
from typing import Annotated
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.routers.auth import get_current_user, UserRead

router = APIRouter()

class CloseStage(BaseModel):
    id: str; name: str; order: int; total_tasks: int; complete_tasks: int
    pct_complete: float; due_date: str; status: str; has_blocked: bool
    has_at_risk: bool; owner: str

class CloseTask(BaseModel):
    id: str; stage_name: str; task_name: str; owner: str; due_date: str
    status: str; function_name: str; days_overdue: int | None = None

STAGES = [
    CloseStage(id='s1', name='Pre-Close',       order=1, total_tasks=12, complete_tasks=12, pct_complete=100, due_date='2026-11-08', status='complete',    has_blocked=False, has_at_risk=False, owner='Meera Joshi'),
    CloseStage(id='s2', name='Journal Entries', order=2, total_tasks=18, complete_tasks=16, pct_complete=87,  due_date='2026-11-14', status='at_risk',     has_blocked=False, has_at_risk=True,  owner='Ravi Verma'),
    CloseStage(id='s3', name='Intercompany',    order=3, total_tasks=14, complete_tasks=10, pct_complete=72,  due_date='2026-11-15', status='in_progress', has_blocked=True,  has_at_risk=False, owner='Ananya Patel'),
    CloseStage(id='s4', name='Reconciliation',  order=4, total_tasks=20, complete_tasks=9,  pct_complete=45,  due_date='2026-11-18', status='in_progress', has_blocked=False, has_at_risk=True,  owner='Suresh Kumar'),
    CloseStage(id='s5', name='Review',          order=5, total_tasks=8,  complete_tasks=0,  pct_complete=0,   due_date='2026-11-20', status='not_started', has_blocked=False, has_at_risk=False, owner='GCC Leader'),
    CloseStage(id='s6', name='Approval',        order=6, total_tasks=4,  complete_tasks=0,  pct_complete=0,   due_date='2026-11-22', status='not_started', has_blocked=False, has_at_risk=False, owner='GCC Leader'),
    CloseStage(id='s7', name='Close',           order=7, total_tasks=4,  complete_tasks=0,  pct_complete=0,   due_date='2026-11-25', status='not_started', has_blocked=False, has_at_risk=False, owner='CFO'),
]

TASKS = [
    CloseTask(id='t1', stage_name='Journal Entries', task_name='Post accruals – Revenue Accounting', owner='Ravi Verma',    due_date='2026-11-13', status='at_risk',     function_name='Revenue Accounting', days_overdue=1),
    CloseTask(id='t2', stage_name='Journal Entries', task_name='FX revaluation entries',              owner='Meera Joshi',  due_date='2026-11-13', status='at_risk',     function_name='Finance Ops',         days_overdue=1),
    CloseTask(id='t3', stage_name='Intercompany',    task_name='IC matching – APAC entities',         owner='Ananya Patel', due_date='2026-11-14', status='blocked',     function_name='Revenue Accounting'),
    CloseTask(id='t4', stage_name='Reconciliation',  task_name='Cash reconciliation – 12 accounts',   owner='Suresh Kumar', due_date='2026-11-16', status='at_risk',     function_name='Finance Ops'),
]

@router.get("/stages", response_model=list[CloseStage])
async def get_close_stages(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return STAGES

@router.get("/tasks", response_model=list[CloseTask])
async def get_close_tasks(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return TASKS

@router.get("/overview")
async def get_close_overview(current_user: Annotated[UserRead, Depends(get_current_user)]):
    total = sum(s.total_tasks for s in STAGES)
    done = sum(s.complete_tasks for s in STAGES)
    return {
        "close_month": "2026-11",
        "overall_pct": round(done / total * 100, 1),
        "stages": len(STAGES),
        "at_risk_stages": sum(1 for s in STAGES if s.has_at_risk),
        "blocked_stages": sum(1 for s in STAGES if s.has_blocked),
        "at_risk_tasks": len([t for t in TASKS if t.status in ('at_risk', 'blocked')]),
    }
