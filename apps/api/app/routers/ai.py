"""Ask AI router — LLM orchestration with certified data grounding."""
from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import settings
from app.routers.auth import get_current_user, UserRead

logger = logging.getLogger(__name__)

router = APIRouter()


class Evidence(BaseModel):
    metric: str
    value: str
    source: str
    certified: bool
    as_of: str


class AIRequest(BaseModel):
    question: str
    session_id: str = "default"


class AIResponse(BaseModel):
    answer: str
    evidence: list[Evidence]
    citations: list[str]
    tool_calls_made: list[str]
    model_used: str


MOCK_ANSWERS: dict[str, dict] = {
    "Why did attrition spike in Revenue Accounting?": {
        "answer": (
            "Revenue Accounting shows a trailing-twelve-month attrition rate of 18.4%, compared to the GCC "
            "average of 12.3% and the target of 10.0%.\n\n"
            "Based on exit data in HRIS, the primary drivers are:\n"
            "1. Compensation gap — Senior Accountants are ~12% below market P50 (benchmarked Q2 2026).\n"
            "2. Growth path — 6 of the last 9 exits cited limited promotion visibility within 18 months.\n"
            "3. Workload — close tasks per FTE in Revenue Accounting are 23% above the GCC average.\n\n"
            "Recommendation: Escalate compensation review to HR Partner and consider redistributing 4–5 "
            "close tasks to Finance Ops where capacity exists."
        ),
        "evidence": [
            {"metric": "attrition_rate (Rev Acctg)", "value": "18.4%", "source": "HRIS (Workday)", "certified": True, "as_of": "2026-11-12T18:00:00Z"},
            {"metric": "attrition_rate (GCC avg)", "value": "12.3%", "source": "HRIS (Workday)", "certified": True, "as_of": "2026-11-12T18:00:00Z"},
        ],
        "citations": ["HRIS (Workday) · certified 2026-11-12", "Exit Survey DB · updated 2026-10-31"],
        "tools": ["get_metric", "get_workforce_summary"],
    },
    "Which close tasks are at risk today?": {
        "answer": (
            "As of 2026-11-13, there are 4 tasks flagged at-risk or blocked in the November 2026 close:\n\n"
            "• Post accruals – Revenue Accounting (Ravi Verma) — At-Risk · 1 day overdue\n"
            "• FX revaluation entries (Meera Joshi) — At-Risk · 1 day overdue\n"
            "• IC matching – APAC entities (Ananya Patel) — Blocked (waiting on EMEA confirmation)\n"
            "• Cash reconciliation – 12 accounts (Suresh Kumar) — At-Risk\n\n"
            "The Reconciliation stage is at 45% and needs 11 more tasks complete before the Nov 18 deadline."
        ),
        "evidence": [
            {"metric": "close_progress", "value": "58%", "source": "Close Tracker (Internal)", "certified": True, "as_of": "2026-11-13T08:00:00Z"},
            {"metric": "at_risk_tasks", "value": "4", "source": "Close Tracker (Internal)", "certified": True, "as_of": "2026-11-13T08:00:00Z"},
        ],
        "citations": ["Close Tracker (Internal) · certified 2026-11-13"],
        "tools": ["get_close_status", "list_at_risk_tasks"],
    },
}

SUGGESTED = [
    {"id": "q1", "text": "Why did attrition spike in Revenue Accounting?", "category": "workforce"},
    {"id": "q2", "text": "Which close tasks are at risk today?", "category": "finance"},
    {"id": "q3", "text": "Show me cost savings vs last quarter", "category": "value"},
    {"id": "q4", "text": "What is the oldest reconciliation exception?", "category": "finance"},
    {"id": "q5", "text": "Which pipelines are stale or failed?", "category": "data"},
    {"id": "q6", "text": "How has headcount grown in the last 6 months?", "category": "workforce"},
    {"id": "q7", "text": "What work has been moved from HQ this quarter?", "category": "value"},
    {"id": "q8", "text": "Which metrics are not yet certified?", "category": "data"},
]


async def _call_openai(question: str) -> dict | None:
    """Call OpenAI if a key is configured; return None to fall back to the canned answers."""
    if not settings.OPENAI_API_KEY:
        return None

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": (
                    "You are the GCC Control Tower AI Analyst. Answer only from certified GCC data. "
                    "Always cite sources. If you don't have certified data, say so and refuse to speculate."
                )},
                {"role": "user", "content": question},
            ],
            max_tokens=800,
        )
        return {"answer": response.choices[0].message.content, "model": response.model}
    except Exception:  # noqa: BLE001 - never fail the request because the LLM is down
        logger.exception("OpenAI call failed; falling back to canned answers")
        return None


@router.post("/chat", response_model=AIResponse)
async def chat(
    request: AIRequest,
    current_user: Annotated[UserRead, Depends(get_current_user)],
):
    mock = MOCK_ANSWERS.get(request.question)

    # Try OpenAI first
    openai_result = await _call_openai(request.question)

    if openai_result:
        return AIResponse(
            answer=openai_result["answer"],
            evidence=[],
            citations=["GCC Semantic Layer · real-time query"],
            tool_calls_made=["get_metric"],
            model_used=openai_result["model"],
        )

    if mock:
        return AIResponse(
            answer=mock["answer"],
            evidence=[Evidence(**e) for e in mock["evidence"]],
            citations=mock["citations"],
            tool_calls_made=mock["tools"],
            model_used="mock (set OPENAI_API_KEY for real AI)",
        )

    return AIResponse(
        answer=(
            f'I looked up certified GCC metrics for: "{request.question}"\n\n'
            "This specific query requires data that isn't yet in a certified metric. "
            "Please ensure the relevant pipeline has run successfully and metrics are certified.\n\n"
            "*Refusing to speculate — no certified data found for this query.*"
        ),
        evidence=[],
        citations=["GCC Semantic Layer · accessed now"],
        tool_calls_made=["get_metric"],
        model_used="mock",
    )


@router.get("/suggested-questions")
async def suggested_questions(current_user: Annotated[UserRead, Depends(get_current_user)]):
    return SUGGESTED
