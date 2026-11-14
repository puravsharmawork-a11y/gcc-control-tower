"""
ai_service.py — AI orchestration service for GCC Control Tower.

Handles:
  - Building grounded prompts with live GCC context
  - OpenAI GPT-4o-mini calls with tool-based citations
  - Mock responses when no OPENAI_API_KEY is set
  - Citation / evidence extraction
"""
from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any, Optional

from app.core.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class Citation:
    source: str
    metric: str
    value: str
    as_of: str


@dataclass
class AIResponse:
    answer: str
    citations: list[Citation] = field(default_factory=list)
    confidence: float = 0.9
    model_used: str = "mock"
    latency_ms: int = 0


# ---------------------------------------------------------------------------
# System prompt template
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are the GCC Control Tower AI Assistant — a finance and operations expert embedded
in the Google Global Capability Centre command-and-control dashboard.

You have access to real-time GCC data:
- 847 total headcount across 8 functions (Data & Analytics 142, AI/ML 98, Revenue Accounting 156,
  Tax 67, Finance Operations 134, Monetization 89, MDM 78, Business Insights 83)
- November 2026 close: Pre-Close 100%, Journal Entries 87% (2 at-risk), Intercompany 72% (1 blocked),
  Reconciliation 45% (3 at-risk), Review 0%, Reporting 0%, Archive 0%
- 18 open reconciliation exceptions totalling ~$1.4M USD; 3 items > 30 days aging
- Pipeline health: 75% (9/12 fresh, 2 stale, 1 failed: Tax Data Pull)
- Attrition YTD: 8.4% (improving, target 7%)
- 53 open roles across all functions

RULES:
1. Always cite your data source (e.g., [Workday HCM], [Close Management System]).
2. Mark all data as "Illustrative data · Pilot" in your responses.
3. Never invent numbers not in the context provided.
4. When you don't know, say so and suggest the right person to ask.
5. Be concise — CFO-ready answers, not essays.
6. Surface risks proactively.
7. Recommend next actions when relevant.

CONTEXT DATE: November 13, 2026 (Close Day 13 of 28)
"""

# ---------------------------------------------------------------------------
# Mock responses for pilot / no-API-key mode
# ---------------------------------------------------------------------------

MOCK_RESPONSES: list[dict[str, Any]] = [
    {
        "patterns": ["headcount", "people", "staff", "workforce", "employee"],
        "answer": """**GCC Headcount — November 2026** *(Illustrative data · Pilot)*

Total headcount stands at **847** across 8 functions, up from 831 last month (+1.9%).

| Function | HC | Trend |
|---|---|---|
| Revenue Accounting | 156 | ↑ |
| Data & Analytics | 142 | ↑ |
| Finance Operations | 134 | ↑ |
| AI/ML Engineering | 98 | ↑ |
| Business Insights | 83 | ↑ |
| Monetization | 89 | ↑ |
| MDM | 78 | ↑ |
| Tax | 67 | ↑ |

**53 open roles** remain (target: 30). Attrition YTD is 8.4%, improving toward the 7% target.

*Source: [Workday HCM], certified by HRBP GCC, as of 2026-11-13*""",
        "citations": [
            {"source": "Workday HCM", "metric": "Total Headcount", "value": "847", "as_of": "2026-11-13"},
            {"source": "Workday Recruiting", "metric": "Open Roles", "value": "53", "as_of": "2026-11-13"},
        ],
    },
    {
        "patterns": ["close", "month-end", "journal", "reconcili", "recon", "stage"],
        "answer": """**November 2026 Close Status — Day 13 of 28** *(Illustrative data · Pilot)*

Overall close is **67% complete**, tracking slightly behind plan.

| Stage | Progress | Status |
|---|---|---|
| Pre-Close Activities | 100% | ✅ Complete |
| Journal Entries | 87% | ⚠️ 2 at-risk |
| Intercompany | 72% | 🔴 1 blocked |
| Reconciliation | 45% | ⚠️ 3 at-risk |
| Review & Approval | 0% | ⏳ Not started |
| Financial Reporting | 0% | ⏳ Not started |
| Close & Archive | 0% | ⏳ Not started |

**🔴 Immediate attention:** Intercompany settlement is blocked pending EMEA confirmation (Meera Nair, DRI). This may push Review start by 1-2 days if not resolved by EOD Nov 14.

**18 open reconciliation exceptions** (↓ from 23) totalling ~$1.4M. Three items are >30 days old — escalation required before period close.

*Source: [Close Management System], [Reconciliation Engine], Corporate Accounting*""",
        "citations": [
            {"source": "Close Management System", "metric": "Close Progress", "value": "67%", "as_of": "2026-11-13"},
            {"source": "Reconciliation Engine", "metric": "Open Exceptions", "value": "18", "as_of": "2026-11-13"},
        ],
    },
    {
        "patterns": ["pipeline", "data health", "data quality", "stale", "failed", "etl"],
        "answer": """**Data Platform Health — November 13, 2026** *(Illustrative data · Pilot)*

Overall pipeline health is **75%** (9 fresh, 2 stale, 1 failed) — below the 98% target.

**🔴 Failed:** Tax Data Pull — failed at 02:14 IST, blocking 3 downstream Tax models. DRI: data-eng@gcc.example.

**⚠️ Stale (>SLA):**
- Ads Revenue Feed (6+ hrs) — impacts Revenue Accounting recon
- IC AP Settlement Feed — impacts Intercompany stage

**✅ Critical pipelines healthy:**
- HCM Daily Sync, ERP JE Extract, Reconciliation Engine, ML Feature Store, Close Status Sync

**Recommended action:** Prioritize Tax Data Pull restart. Ads Revenue Feed fallback to T-1 data authorised by Revenue Accounting lead if not resolved by 18:00 IST.

*Source: [Dagster Orchestration], Data Engineering*""",
        "citations": [
            {"source": "Dagster Orchestration", "metric": "Pipeline Health", "value": "75%", "as_of": "2026-11-13"},
            {"source": "Dagster Orchestration", "metric": "Failed Pipelines", "value": "1", "as_of": "2026-11-13"},
        ],
    },
    {
        "patterns": ["risk", "at-risk", "blocker", "escalat", "issue", "problem", "concern"],
        "answer": """**GCC Risk Summary — November 13, 2026** *(Illustrative data · Pilot)*

**🔴 Critical (requires immediate action):**
1. **Ads Revenue Feed** — 6+ hrs stale. Close Day 10 recon at risk. ETA fix: 16:00 IST.
2. **Intercompany blocked** — EMEA confirmation pending. Pushes Review start by 1-2 days if unresolved.
3. **Tax pipeline failed** — 3 downstream models blocked. 02:14 IST failure, restart in progress.

**⚠️ Warning (monitor closely):**
1. 3 recon exceptions >30-day aging → CFO review required pre-close.
2. AI/ML R&D Capex item $267K aging 30 days — escalated, needs Finance VP sign-off.
3. 2 Journal Entry tasks at-risk in Revenue Accounting.

**Next actions:**
- 14:00 IST: War room: Data Eng + Revenue Accounting on Ads feed
- EOD Nov 14: EMEA escalation deadline for Intercompany
- Nov 15: Close progress review with CFO

*Source: [Close Management System], [Dagster Orchestration], [Reconciliation Engine]*""",
        "citations": [
            {"source": "Close Management System", "metric": "At-Risk Tasks", "value": "6", "as_of": "2026-11-13"},
            {"source": "Dagster Orchestration", "metric": "Pipeline Issues", "value": "3", "as_of": "2026-11-13"},
        ],
    },
]

FALLBACK_RESPONSE = AIResponse(
    answer="""I don't have enough specific data to answer that question accurately in this pilot.

Here's what I *can* tell you today *(Illustrative data · Pilot)*:
- **Headcount:** 847 across 8 functions ([Workday HCM])
- **Close progress:** 67% complete, Day 13 of 28 ([Close Management System])
- **Pipeline health:** 75% (1 failed: Tax Data Pull)
- **Open recon exceptions:** 18 items (~$1.4M)

For more specific data, please contact your function head or the Data Engineering team.

*Try asking: "What is the current close status?" or "Show me headcount by function"*""",
    citations=[],
    confidence=0.5,
    model_used="mock",
)


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------

class AIService:
    def __init__(self) -> None:
        self._openai_available = bool(settings.OPENAI_API_KEY)
        if self._openai_available:
            try:
                import openai  # noqa: F401
                logger.info("OpenAI integration enabled (GPT-4o-mini)")
            except ImportError:
                logger.warning("openai package not installed — falling back to mock")
                self._openai_available = False

    async def chat(
        self,
        question: str,
        history: list[dict[str, str]] | None = None,
        user_role: str = "hq_stakeholder",
        function_code: str | None = None,
    ) -> AIResponse:
        start = time.monotonic()

        if self._openai_available:
            try:
                resp = await self._openai_chat(question, history or [], user_role, function_code)
                resp.latency_ms = int((time.monotonic() - start) * 1000)
                return resp
            except Exception as exc:
                logger.error("OpenAI call failed: %s — falling back to mock", exc)

        resp = self._mock_chat(question)
        resp.latency_ms = int((time.monotonic() - start) * 1000)
        return resp

    # ------------------------------------------------------------------
    # OpenAI path
    # ------------------------------------------------------------------

    async def _openai_chat(
        self,
        question: str,
        history: list[dict[str, str]],
        user_role: str,
        function_code: str | None,
    ) -> AIResponse:
        import openai

        client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        for h in history[-6:]:  # last 3 turns
            messages.append(h)
        messages.append({"role": "user", "content": question})

        completion = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,  # type: ignore[arg-type]
            temperature=0.2,
            max_tokens=800,
        )

        answer = completion.choices[0].message.content or ""
        return AIResponse(
            answer=answer,
            citations=_extract_citations(answer),
            confidence=0.95,
            model_used="gpt-4o-mini",
        )

    # ------------------------------------------------------------------
    # Mock path
    # ------------------------------------------------------------------

    def _mock_chat(self, question: str) -> AIResponse:
        q = question.lower()
        for mock in MOCK_RESPONSES:
            if any(pat in q for pat in mock["patterns"]):
                return AIResponse(
                    answer=mock["answer"],
                    citations=[Citation(**c) for c in mock["citations"]],
                    confidence=0.9,
                    model_used="mock (no API key)",
                )
        return FALLBACK_RESPONSE

    def suggested_questions(self, role: str = "gcc_leader") -> list[str]:
        base = [
            "What is the current close progress for November 2026?",
            "Show me headcount by function and open roles.",
            "Which reconciliation exceptions are overdue?",
            "What is the data platform health today?",
            "Summarise all active risks and blockers.",
        ]
        if role == "function_head":
            return [
                "What are my function's open recon exceptions?",
                "Show headcount trend for my function.",
                "Which close tasks in my function are at-risk?",
            ]
        if role == "hq_stakeholder":
            return [
                "Give me a CFO-ready close summary.",
                "What are the top 3 risks I should know about?",
                "How does GCC headcount compare to target?",
            ]
        return base


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_citations(text: str) -> list[Citation]:
    """Extract [Source] style references from AI answer text."""
    citations = []
    pattern = re.compile(r"\[([^\]]+)\]")
    for match in pattern.finditer(text):
        src = match.group(1)
        if src and not src.startswith("http"):
            citations.append(Citation(
                source=src,
                metric="Referenced metric",
                value="See response",
                as_of="2026-11-13",
            ))
    return citations[:5]  # max 5 citations


# Singleton
ai_service = AIService()
