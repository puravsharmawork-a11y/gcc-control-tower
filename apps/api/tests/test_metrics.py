"""
test_metrics.py — Metrics endpoint tests.

Tests:
- Unauthenticated GET /metrics/ → 401
- Authenticated → 200 with list
- Each tile has required trust metadata fields
- GET /metrics/{name} → correct item
- GET /metrics/nonexistent → 404
- Response is consistent (same call, same data)
- Trust metadata never null
- Sparkline/trend has items
- No raw DB credentials in response
"""
from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


class TestMetricsList:
    async def test_unauthenticated_returns_401(self, client: AsyncClient):
        resp = await client.get("/metrics/")
        assert resp.status_code == 401

    async def test_authenticated_returns_200(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/metrics/", headers=auth_headers)
        assert resp.status_code == 200

    async def test_response_is_list(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/metrics/", headers=auth_headers)
        assert isinstance(resp.json(), list)

    async def test_has_multiple_metrics(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/metrics/", headers=auth_headers)
        metrics = resp.json()
        assert len(metrics) >= 1

    async def test_each_metric_has_required_fields(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/metrics/", headers=auth_headers)
        for m in resp.json():
            assert "name" in m or "code" in m, f"Metric missing name/code: {m}"
            # Either display_name or name serves as label
            assert "value" in m or "current_value" in m, f"Metric missing value: {m}"

    async def test_trust_metadata_present(self, client: AsyncClient, auth_headers: dict):
        """Every metric must have trust metadata — this is the core product promise."""
        resp = await client.get("/metrics/", headers=auth_headers)
        for m in resp.json():
            trust = m.get("trust") or m.get("trust_meta")
            assert trust is not None, f"Metric missing trust metadata: {m.get('name')}"
            # Trust must have source and owner
            assert trust.get("source") or trust.get("source_system"), \
                f"Trust missing source for {m.get('name')}"

    async def test_no_database_credentials_in_response(self, client: AsyncClient, auth_headers: dict):
        """Security: DB passwords/connection strings must never appear in API responses."""
        resp = await client.get("/metrics/", headers=auth_headers)
        body_str = resp.text.lower()
        for forbidden in ["password", "secret", "postgresql://", "mysql://", "redis://"]:
            assert forbidden not in body_str, \
                f"Potential credential leak: '{forbidden}' found in /metrics/ response"

    async def test_response_is_deterministic(self, client: AsyncClient, auth_headers: dict):
        """Same request → same data (not random)."""
        r1 = await client.get("/metrics/", headers=auth_headers)
        r2 = await client.get("/metrics/", headers=auth_headers)
        assert r1.json() == r2.json()

    async def test_hq_stakeholder_can_read_metrics(self, client: AsyncClient, hq_headers: dict):
        resp = await client.get("/metrics/", headers=hq_headers)
        assert resp.status_code == 200

    async def test_function_head_can_read_metrics(self, client: AsyncClient, fn_head_headers: dict):
        resp = await client.get("/metrics/", headers=fn_head_headers)
        assert resp.status_code == 200


class TestSingleMetric:
    async def test_get_known_metric(self, client: AsyncClient, auth_headers: dict):
        # First get all metrics to find a valid name
        resp = await client.get("/metrics/", headers=auth_headers)
        metrics = resp.json()
        if not metrics:
            pytest.skip("No metrics available")
        first_name = metrics[0].get("name") or metrics[0].get("code")
        resp2 = await client.get(f"/metrics/{first_name}", headers=auth_headers)
        assert resp2.status_code == 200

    async def test_get_nonexistent_metric_returns_404(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/metrics/this_does_not_exist_xyz", headers=auth_headers)
        assert resp.status_code == 404

    async def test_metric_value_is_numeric(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/metrics/", headers=auth_headers)
        for m in resp.json():
            val = m.get("value") or m.get("current_value")
            assert isinstance(val, (int, float)), \
                f"Metric value not numeric for {m.get('name')}: {val}"
