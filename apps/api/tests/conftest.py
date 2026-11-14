"""Shared pytest fixtures for the GCC Control Tower backend tests.

Every test gets a brand-new in-memory SQLite database (via aiosqlite) with the
four demo users already inserted, so the suite needs NO Docker, PostgreSQL or
Redis.  The schema comes from the ORM models; ``test_schema_sync.py`` separately
proves those models match the real Alembic migration on PostgreSQL.
"""
from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from functools import cache

# Force an isolated test configuration BEFORE the app is imported, so a developer's
# real apps/api/.env (or shell variables) can never be touched by the tests.
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["REDIS_URL"] = "redis://localhost:6379/0"
os.environ["SECRET_KEY"] = "test-secret-key-must-be-32chars-xx"
os.environ["ENVIRONMENT"] = "test"
os.environ["OPENAI_API_KEY"] = ""

import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # noqa: E402

from app.core.database import get_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models import Base, GCCFunction, User, UserRole  # noqa: E402
from main import app  # noqa: E402

DEMO_USERS = [
    ("leader@gcc.example", "Purav Shah", "demo123", UserRole.gcc_leader, None),
    ("head@gcc.example", "Ravi Verma", "demo123", UserRole.function_head, "Revenue Accounting"),
    ("hq@gcc.example", "Jane Miller", "demo123", UserRole.hq_stakeholder, None),
    ("admin@gcc.example", "Admin", "admin123", UserRole.admin, None),
]

# bcrypt is deliberately slow - hash each password once per test run, not once per test.
_hash = cache(hash_password)


@pytest_asyncio.fixture
async def session_factory() -> AsyncGenerator[async_sessionmaker[AsyncSession], None]:
    """Fresh schema + demo users in a new in-memory database for every test."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with factory() as session:
        revenue = GCCFunction(code="REVENUE_ACCT", name="Revenue Accounting", cost_center="CC-RA-003")
        session.add(revenue)
        await session.flush()
        for email, full_name, password, role, function_name in DEMO_USERS:
            session.add(
                User(
                    email=email,
                    full_name=full_name,
                    hashed_password=_hash(password),
                    role=role,
                    function_id=revenue.id if function_name else None,
                )
            )
        await session.commit()

    yield factory
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """HTTP client whose requests use the per-test database."""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.clear()


async def _login(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    resp = await client.post("/auth/token", data={"username": email, "password": password})
    assert resp.status_code == 200, f"Login failed for {email}: {resp.text}"
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient) -> dict[str, str]:
    """Bearer headers for the GCC Leader demo account."""
    return await _login(client, "leader@gcc.example", "demo123")


@pytest_asyncio.fixture
async def fn_head_headers(client: AsyncClient) -> dict[str, str]:
    """Bearer headers for the Function Head demo account."""
    return await _login(client, "head@gcc.example", "demo123")


@pytest_asyncio.fixture
async def hq_headers(client: AsyncClient) -> dict[str, str]:
    """Bearer headers for the HQ Stakeholder demo account."""
    return await _login(client, "hq@gcc.example", "demo123")
