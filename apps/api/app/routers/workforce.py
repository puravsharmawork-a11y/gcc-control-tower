"""Workforce router."""
from __future__ import annotations
from typing import Annotated
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.routers.auth import get_current_user, UserRead

router = APIRouter()

class FunctionSummary(BaseModel):
    id: str; name: str; headcount: int; attrition_rate: float
    cost_per_fte: float; open_roles: int; sla_score: float

FUNCTIONS = [
    FunctionSummary(id='f1', name='Data & Analytics',   headcount=142, attrition_rate=11.2, cost_per_fte=17800, open_roles=8,  sla_score=94),
    FunctionSummary(id='f2', name='AI/ML',              headcount=98,  attrition_rate=14.8, cost_per_fte=21200, open_roles=12, sla_score=89),
    FunctionSummary(id='f3', name='Revenue Accounting', headcount=156, attrition_rate=18.4, cost_per_fte=16400, open_roles=6,  sla_score=91),
    FunctionSummary(id='f4', name='Tax',                headcount=67,  attrition_rate=9.3,  cost_per_fte=18900, open_roles=3,  sla_score=97),
    FunctionSummary(id='f5', name='Finance Ops',        headcount=134, attrition_rate=12.7, cost_per_fte=15600, open_roles=9,  sla_score=88),
    FunctionSummary(id='f6', name='Monetization',       headcount=89,  attrition_rate=10.1, cost_per_fte=19800, open_roles=5,  sla_score=95),
    FunctionSummary(id='f7', name='MDM',                headcount=78,  attrition_rate=8.6,  cost_per_fte=17200, open_roles=2,  sla_score=93),
    FunctionSummary(id='f8', name='Business Insights',  headcount=83,  attrition_rate=11.9, cost_per_fte=18100, open_roles=4,  sla_score=96),
]

@router.get("/summary", response_model=list[FunctionSummary])
async def get_workforce_summary(current_user: Annotated[UserRead, Depends(get_current_user)]):
    if current_user.role == "function_head" and current_user.function_name:
        return [f for f in FUNCTIONS if f.name == current_user.function_name]
    return FUNCTIONS

@router.get("/totals")
async def get_totals(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return {
        "total_headcount": sum(f.headcount for f in FUNCTIONS),
        "avg_attrition_rate": round(sum(f.attrition_rate for f in FUNCTIONS) / len(FUNCTIONS), 1),
        "avg_cost_per_fte": round(sum(f.cost_per_fte for f in FUNCTIONS) / len(FUNCTIONS)),
        "total_open_roles": sum(f.open_roles for f in FUNCTIONS),
    }
