"""Reconciliation exceptions router."""
from __future__ import annotations
from typing import Annotated
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.routers.auth import get_current_user, UserRead

router = APIRouter()

class ReconException(BaseModel):
    id: str; account: str; amount: float; currency: str; owner: str
    function_name: str; days_open: int; status: str; last_updated: str

EXCEPTIONS = [
    ReconException(id='r1',  account='Cash – HDFC 4512',        amount=184200,  currency='USD', owner='Suresh Kumar', function_name='Finance Ops',         days_open=47, status='escalated', last_updated='2026-10-27'),
    ReconException(id='r2',  account='AR – Google LLC',          amount=523000,  currency='USD', owner='Priya Nair',   function_name='Revenue Accounting',  days_open=38, status='in_review', last_updated='2026-11-01'),
    ReconException(id='r3',  account='Prepaid Insurance',        amount=92100,   currency='USD', owner='Amit Shah',    function_name='Finance Ops',         days_open=31, status='open',      last_updated='2026-11-02'),
    ReconException(id='r4',  account='IC Payable – US HQ',       amount=1200000, currency='USD', owner='Ananya Patel', function_name='Revenue Accounting',  days_open=29, status='in_review', last_updated='2026-11-04'),
    ReconException(id='r5',  account='Deferred Revenue – SaaS',  amount=341000,  currency='USD', owner='Ravi Verma',   function_name='Monetization',        days_open=22, status='open',      last_updated='2026-11-08'),
    ReconException(id='r6',  account='Accrued Payroll',          amount=78400,   currency='USD', owner='Meera Joshi',  function_name='Finance Ops',         days_open=18, status='open',      last_updated='2026-11-09'),
    ReconException(id='r7',  account='GST Recoverable',          amount=44200,   currency='USD', owner='Deepa Rao',    function_name='Tax',                 days_open=15, status='in_review', last_updated='2026-11-10'),
    ReconException(id='r8',  account='Bank – Citibank USD',      amount=12300,   currency='USD', owner='Suresh Kumar', function_name='Finance Ops',         days_open=12, status='open',      last_updated='2026-11-11'),
    ReconException(id='r9',  account='Vendor Advances',          amount=29700,   currency='USD', owner='Priya Nair',   function_name='Revenue Accounting',  days_open=9,  status='open',      last_updated='2026-11-12'),
    ReconException(id='r10', account='TDS Payable',              amount=8900,    currency='USD', owner='Deepa Rao',    function_name='Tax',                 days_open=7,  status='open',      last_updated='2026-11-13'),
    ReconException(id='r11', account='Subscription Revenue',     amount=156000,  currency='USD', owner='Ravi Verma',   function_name='Monetization',        days_open=6,  status='open',      last_updated='2026-11-13'),
    ReconException(id='r12', account='IC Receivable – EMEA',     amount=234000,  currency='USD', owner='Ananya Patel', function_name='Revenue Accounting',  days_open=4,  status='open',      last_updated='2026-11-13'),
]

@router.get("/exceptions", response_model=list[ReconException])
async def list_exceptions(
    current_user: Annotated[UserRead, Depends(get_current_user)],
    sort_by: str = "days_open",
):
    data = EXCEPTIONS.copy()
    if sort_by == "amount":
        data.sort(key=lambda x: x.amount, reverse=True)
    else:
        data.sort(key=lambda x: x.days_open, reverse=True)
    # Row-level security: function_head sees only their function
    if current_user.role == "function_head" and current_user.function_name:
        data = [e for e in data if e.function_name == current_user.function_name]
    return data

@router.get("/summary")
async def recon_summary(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return {
        "total": len(EXCEPTIONS),
        "escalated": sum(1 for e in EXCEPTIONS if e.status == 'escalated'),
        "oldest_days": max(e.days_open for e in EXCEPTIONS),
        "total_amount": sum(e.amount for e in EXCEPTIONS),
    }
