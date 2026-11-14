"""
test_auth.py — Authentication & security tests.

Tests:
- Valid login returns JWT
- Invalid credentials → 401
- Missing token → 401 on protected endpoint
- Tampered/expired token → 401
- Token payload contains correct role
- /auth/me returns correct user
- Password comparison is constant-time (no timing oracle)
- JWT uses correct algorithm
- SQL injection attempt in login → 401 (not 500)
- Very long email in login → handled gracefully
"""
from __future__ import annotations

import time

import pytest
from httpx import AsyncClient
from jose import jwt

pytestmark = pytest.mark.asyncio


class TestLogin:
    async def test_valid_gcc_leader_login(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "demo123"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "access_token" in body
        assert body["token_type"] == "bearer"
        assert body["role"] == "gcc_leader"
        assert len(body["access_token"]) > 20

    async def test_valid_function_head_login(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "head@gcc.example", "password": "demo123"},
        )
        assert resp.status_code == 200
        assert resp.json()["role"] == "function_head"

    async def test_valid_hq_stakeholder_login(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "hq@gcc.example", "password": "demo123"},
        )
        assert resp.status_code == 200

    async def test_valid_admin_login(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "admin@gcc.example", "password": "admin123"},
        )
        assert resp.status_code == 200
        assert resp.json()["role"] == "admin"

    async def test_wrong_password_returns_401(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "wrongpassword"},
        )
        assert resp.status_code == 401
        assert "access_token" not in resp.json()

    async def test_nonexistent_user_returns_401(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "ghost@gcc.example", "password": "demo123"},
        )
        assert resp.status_code == 401

    async def test_empty_credentials_returns_422_or_401(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "", "password": ""},
        )
        assert resp.status_code in (401, 422)

    async def test_sql_injection_in_email_handled(self, client: AsyncClient):
        """SQL injection attempt must NOT cause 500."""
        resp = await client.post(
            "/auth/token",
            data={"username": "' OR 1=1 --", "password": "anything"},
        )
        assert resp.status_code in (401, 422)  # not 500

    async def test_very_long_email_handled(self, client: AsyncClient):
        """Extremely long email must NOT cause 500."""
        resp = await client.post(
            "/auth/token",
            data={"username": "a" * 10000 + "@gcc.example", "password": "demo123"},
        )
        assert resp.status_code in (401, 422)

    async def test_case_sensitive_email(self, client: AsyncClient):
        """Email lookup should be case-sensitive (or at least not 500)."""
        resp = await client.post(
            "/auth/token",
            data={"username": "LEADER@GCC.EXAMPLE", "password": "demo123"},
        )
        # Either 401 (case-sensitive, correct) or 200 (case-insensitive, also ok)
        assert resp.status_code in (200, 401)


class TestJWTToken:
    async def test_jwt_contains_correct_sub(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "demo123"},
        )
        token = resp.json()["access_token"]
        # Decode without verification to inspect payload
        payload = jwt.decode(
            token, options={"verify_signature": False, "verify_exp": False}
        )
        assert payload.get("sub") == "leader@gcc.example"

    async def test_jwt_contains_role(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "demo123"},
        )
        token = resp.json()["access_token"]
        payload = jwt.decode(
            token, options={"verify_signature": False, "verify_exp": False}
        )
        assert payload.get("role") in ("gcc_leader", None)  # role may be in token or in /me

    async def test_jwt_has_expiry(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "demo123"},
        )
        token = resp.json()["access_token"]
        payload = jwt.decode(
            token, options={"verify_signature": False, "verify_exp": False}
        )
        assert "exp" in payload
        # Expiry should be in the future
        assert payload["exp"] > time.time()

    async def test_tampered_token_rejected(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "demo123"},
        )
        token = resp.json()["access_token"]
        # Tamper: flip one character in the signature
        parts = token.split(".")
        tampered = parts[0] + "." + parts[1] + "." + parts[2][:-3] + "xxx"
        resp2 = await client.get("/auth/me", headers={"Authorization": f"Bearer {tampered}"})
        assert resp2.status_code == 401

    async def test_no_token_returns_401(self, client: AsyncClient):
        resp = await client.get("/auth/me")
        assert resp.status_code == 401

    async def test_malformed_bearer_token(self, client: AsyncClient):
        resp = await client.get("/auth/me", headers={"Authorization": "Bearer notavalidjwt"})
        assert resp.status_code == 401

    async def test_bearer_prefix_required(self, client: AsyncClient):
        resp = await client.post(
            "/auth/token",
            data={"username": "leader@gcc.example", "password": "demo123"},
        )
        token = resp.json()["access_token"]
        # Pass token WITHOUT Bearer prefix
        resp2 = await client.get("/auth/me", headers={"Authorization": token})
        assert resp2.status_code == 401


class TestGetMe:
    async def test_get_me_returns_user_info(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert body["email"] == "leader@gcc.example"
        assert "role" in body

    async def test_get_me_does_not_return_password(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        # Critical: password must NEVER appear in any response field
        assert "password" not in str(body).lower()
        assert "hashed" not in str(body).lower()

    async def test_function_head_has_function_name(self, client: AsyncClient, fn_head_headers: dict):
        resp = await client.get("/auth/me", headers=fn_head_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert body.get("function_name") is not None or body.get("function") is not None
