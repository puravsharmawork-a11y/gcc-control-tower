"""Metrics router — returns certified KPI tiles."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.routers.auth import get_current_user, UserRead

router = APIRouter()

# ── Schemas ──────────────────────────────────────────────────────────────────

class TrustMeta(BaseModel):
    source: str
    owner: str
    certification: str
    as_of: str
    freshness_ok: bool


class TrendPoint(BaseModel):
    date: str
    value: float


class MetricTile(BaseModel):
    name: str
    display_name: str
    value: float
    unit: str
    target: float | None = None
    trend: list[TrendPoint]
    delta_pct: float
    delta_direction: str
    trust: TrustMeta
    prefix: str | None = None
    suffix: str | None = None


# ── Mock data ─────────────────────────────────────────────────────────────────

MONTHS = ["2025-11","2025-12","2026-01","2026-02","2026-03","2026-04",
          "2026-05","2026-06","2026-07","2026-08","2026-09","2026-10","2026-11"]

METRICS: dict[str, MetricTile] = {
    "headcount_total": MetricTile(
        name="headcount_total", display_name="Total Headcount", value=847, unit="people", target=900,
        trend=[TrendPoint(date=d, value=798 + i * 4) for i, d in enumerate(MONTHS)],
        delta_pct=3.2, delta_direction="up",
        trust=TrustMeta(source="HRIS (Workday)", owner="HR Partner", certification="certified",
                        as_of="2026-11-12T18:00:00Z", freshness_ok=True),
    ),
    "attrition_rate": MetricTile(
        name="attrition_rate", display_name="Attrition Rate (TTM)", value=12.3, unit="%", target=10.0,
        trend=[TrendPoint(date=d, value=round(14.1 - i * 0.15, 1)) for i, d in enumerate(MONTHS)],
        delta_pct=-1.4, delta_direction="down",
        trust=TrustMeta(source="HRIS (Workday)", owner="HR Partner", certification="certified",
                        as_of="2026-11-12T18:00:00Z", freshness_ok=True),
        suffix="%",
    ),
    "cost_per_fte": MetricTile(
        name="cost_per_fte", display_name="Cost per FTE", value=18200, unit="USD/year", target=19000,
        trend=[TrendPoint(date=d, value=17400 + i * 65) for i, d in enumerate(MONTHS)],
        delta_pct=4.6, delta_direction="up",
        trust=TrustMeta(source="Finance ERP (Oracle)", owner="CFO Office", certification="certified",
                        as_of="2026-11-01T00:00:00Z", freshness_ok=True),
        prefix="$",
    ),
    "work_moved_hq": MetricTile(
        name="work_moved_hq", display_name="Work Moved from HQ", value=234, unit="processes", target=200,
        trend=[TrendPoint(date=d, value=180 + i * 4) for i, d in enumerate(MONTHS)],
        delta_pct=17.0, delta_direction="up",
        trust=TrustMeta(source="Jira Cloud", owner="GCC Leader", certification="certified",
                        as_of="2026-11-10T12:00:00Z", freshness_ok=True),
    ),
    "automation_savings": MetricTile(
        name="automation_savings", display_name="Automation Savings (YTD)", value=2340000, unit="USD",
        trend=[TrendPoint(date=d, value=180000 + i * 150000) for i, d in enumerate(MONTHS)],
        delta_pct=17.0, delta_direction="up",
        trust=TrustMeta(source="Finance ERP (Oracle)", owner="Finance Ops Lead", certification="certified",
                        as_of="2026-11-01T00:00:00Z", freshness_ok=True),
        prefix="$",
    ),
    "close_progress": MetricTile(
        name="close_progress", display_name="Close Progress (Nov 2026)", value=58, unit="%",
        trend=[TrendPoint(date=f"2026-11-{str(i+1).zfill(2)}", value=i*4+2) for i in range(13)],
        delta_pct=8, delta_direction="up",
        trust=TrustMeta(source="Close Tracker (Internal)", owner="Finance Ops Lead", certification="certified",
                        as_of="2026-11-13T08:00:00Z", freshness_ok=True),
        suffix="% done",
    ),
}


@router.get("/{name}", response_model=MetricTile)
async def get_metric(
    name: str,
    current_user: Annotated[UserRead, Depends(get_current_user)],
):
    from fastapi import HTTPException, status
    metric = METRICS.get(name)
    if not metric:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Metric '{name}' not found.")
    return metric


@router.get("/", response_model=list[MetricTile])
async def list_metrics(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return list(METRICS.values())
