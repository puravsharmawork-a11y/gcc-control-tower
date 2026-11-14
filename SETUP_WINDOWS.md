# Manual setup on Windows (no Docker for the app)

Run everything from the project root in the VS Code terminal. Replace `5433`/password with yours.

## 1. Database (once)
```
"C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -p 5433 -c "CREATE DATABASE gcc_control_tower;"
```
(Redis: `docker start gcc_redis`, or any Redis on port 6379. The API still runs if Redis is down.)

## 2. Backend
```
cd apps\api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
```
Edit `apps\api\.env`: set `DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5433/gcc_control_tower`
(URL-encode special characters in the password: `@`=%40, `#`=%23, `%`=%25) and a real `SECRET_KEY`
(`python -c "import secrets; print(secrets.token_hex(32))"`).

Create the tables, load demo data, start the API:
```
alembic upgrade head
python -m app.services.seed_service
uvicorn main:app --reload --port 8000
```
Open http://localhost:8000/docs.

If an earlier failed attempt left half-created tables, reset first:
```
"C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -p 5433 -d gcc_control_tower -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
```

Tests (no database needed): `pytest`

## 3. Frontend (new terminal)
```
cd apps\web
pnpm install
copy .env.example .env.local
pnpm dev
```
Open http://localhost:3000. Demo logins: `leader@gcc.example` / `demo123` (also `head@`, `hq@` with `demo123`, `admin@` / `admin123`).
