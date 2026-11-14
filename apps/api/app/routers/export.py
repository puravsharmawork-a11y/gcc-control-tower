"""Export router — Executive Brief PDF."""
from __future__ import annotations
from typing import Annotated
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from app.routers.auth import get_current_user, UserRead

router = APIRouter()


@router.post("/brief")
async def export_executive_brief(current_user: Annotated[UserRead, Depends(get_current_user)]):
    """Generate Executive Brief. In production this returns a PDF; here returns JSON summary."""
    return {
        "status": "generated",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": current_user.name,
        "format": "json (PDF requires WKHTMLTOPDF in production)",
        "sections": [
            {"section": "GCC Summary", "data": {"headcount": 847, "target": 900, "attrition_pct": 12.3}},
            {"section": "Finance Close", "data": {"progress_pct": 58, "at_risk_tasks": 4, "open_exceptions": 12}},
            {"section": "Data Trust", "data": {"certified_metrics": 11, "total_metrics": 15, "failed_pipelines": 2}},
            {"section": "Value to HQ", "data": {"automation_savings_usd": 2340000, "processes_moved": 234, "cost_savings_vs_us_usd": 64669400}},
        ],
        "five_hq_questions": [
            {"question": "How big is your India team?", "answer": "847 people · target 900 · +3.2% QoQ"},
            {"question": "Is finance running smoothly?", "answer": "November close 58% · 4 tasks at risk"},
            {"question": "Can I trust the numbers?", "answer": "11/15 metrics certified · 2 pipelines failed"},
            {"question": "Are you using technology?", "answer": "234 processes automated · $2.34M savings YTD"},
            {"question": "Why give India more scope?", "answer": "$76.7k saved per FTE vs US equivalent annually"},
        ],
    }
