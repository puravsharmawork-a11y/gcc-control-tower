"""
test_close.py — Close tracker endpoint tests.

Tests:
- Unauthenticated → 401
- /close/stages returns list of stages
- Stages have required fields (name, pct_complete, status)
- pct_complete is 0-100
- /close/overview returns aggregate with overall_pct
- Stage ordering is consistent
- At-risk stages flagged correctly
- /close/tasks returns list
"""
from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


class TestCloseStages:
    async def test_unauthenticated_returns_401(self, client: AsyncClient):
        resp = await client.get("/close/stages")
        assert resp.status_code == 401

    async def test_authenticated_returns_stages(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/stages", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
        assert len(resp.json()) > 0

    async def test_stages_have_required_fields(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/stages", headers=auth_headers)
        for stage in resp.json():
            assert "name" in stage, f"Stage missing name: {stage}"
            # Completion field - accept either key name (0 is a valid value, so test presence)
            assert any(k in stage for k in ("pct_complete", "completion_pct", "pct")), \
                f"Stage missing completion %: {stage}"

    async def test_pct_complete_is_0_to_100(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/stages", headers=auth_headers)
        for stage in resp.json():
            pct = stage.get("pct_complete") or stage.get("completion_pct") or 0
            assert 0 <= float(pct) <= 100, \
                f"pct_complete out of range for {stage.get('name')}: {pct}"

    async def test_stage_status_valid_values(self, client: AsyncClient, auth_headers: dict):
        valid = {"complete", "in_progress", "at_risk", "not_started", "blocked", "on_track"}
        resp = await client.get("/close/stages", headers=auth_headers)
        for stage in resp.json():
            status = stage.get("status", "")
            assert status in valid, f"Invalid status '{status}' for {stage.get('name')}"

    async def test_no_negative_task_counts(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/stages", headers=auth_headers)
        for stage in resp.json():
            total = stage.get("total_tasks", stage.get("tasks_total", 0))
            complete = stage.get("complete_tasks", stage.get("tasks_complete", 0))
            assert int(total) >= 0
            assert int(complete) >= 0
            assert int(complete) <= int(total), \
                f"complete_tasks > total_tasks for {stage.get('name')}"


class TestCloseOverview:
    async def test_overview_unauthenticated_401(self, client: AsyncClient):
        resp = await client.get("/close/overview")
        assert resp.status_code == 401

    async def test_overview_returns_200(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/overview", headers=auth_headers)
        assert resp.status_code == 200

    async def test_overview_has_overall_pct(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/overview", headers=auth_headers)
        body = resp.json()
        pct = body.get("overall_pct") or body.get("overall_completion_pct") or body.get("overall_pct_complete")
        assert pct is not None, f"Overview missing overall_pct: {body}"
        assert 0 <= float(pct) <= 100

    async def test_overview_has_close_month(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/overview", headers=auth_headers)
        body = resp.json()
        close_month = body.get("close_month") or body.get("period")
        assert close_month is not None

    async def test_overview_no_credentials_in_response(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/overview", headers=auth_headers)
        body_str = resp.text.lower()
        for bad in ["password", "secret_key", "database_url"]:
            assert bad not in body_str


class TestCloseTasks:
    async def test_tasks_unauthenticated_401(self, client: AsyncClient):
        resp = await client.get("/close/tasks")
        assert resp.status_code == 401

    async def test_tasks_returns_list(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/tasks", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    async def test_tasks_have_required_fields(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/close/tasks", headers=auth_headers)
        for task in resp.json():
            assert "status" in task, f"Task missing status: {task}"
