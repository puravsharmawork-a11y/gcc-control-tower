"""Guards against the original bug: ORM models and the database schema drifting apart.

Needs a real, EMPTY PostgreSQL database.  Skipped unless MIGRATION_TEST_DATABASE_URL is set, e.g.

    MIGRATION_TEST_DATABASE_URL=postgresql+asyncpg://postgres:pw@localhost:5433/gcc_migration_test pytest -m integration

(CI sets it automatically.)  It applies every migration, checks the models produce no
schema differences, then proves the downgrade and a second upgrade also work.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

API_DIR = Path(__file__).resolve().parents[1]
DB_URL = os.environ.get("MIGRATION_TEST_DATABASE_URL")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not DB_URL, reason="MIGRATION_TEST_DATABASE_URL not set"),
]


def _alembic(*args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "DATABASE_URL": DB_URL or "", "ENVIRONMENT": "test"}
    return subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=API_DIR,
        env=env,
        capture_output=True,
        text=True,
    )


def test_migrations_and_models_agree():
    up = _alembic("upgrade", "head")
    assert up.returncode == 0, f"alembic upgrade failed:\n{up.stderr}"

    # `alembic check` exits non-zero if the models differ from the migrated database.
    check = _alembic("check")
    assert check.returncode == 0, (
        "ORM models and migrations are out of sync - create a new migration "
        f"(alembic revision --autogenerate) or fix the models:\n{check.stdout}\n{check.stderr}"
    )

    down = _alembic("downgrade", "base")
    assert down.returncode == 0, f"alembic downgrade failed:\n{down.stderr}"

    again = _alembic("upgrade", "head")
    assert again.returncode == 0, f"second alembic upgrade failed:\n{again.stderr}"
