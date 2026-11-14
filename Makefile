.PHONY: dev seed migrate test lint build logs stop reset clean help

## ─────────────────────────────────────────────────────────────────
##  GCC Control Tower — Developer Makefile
##  Usage: make <target>
## ─────────────────────────────────────────────────────────────────

help:
	@echo ""
	@echo "GCC Control Tower — available commands:"
	@echo ""
	@echo "  make dev      Start all services (Docker Compose)"
	@echo "  make seed     Seed database with mock data"
	@echo "  make migrate  Run Alembic database migrations"
	@echo "  make test     Run all tests (backend + frontend)"
	@echo "  make lint     Run linters (ruff + eslint)"
	@echo "  make build    Build all Docker images"
	@echo "  make logs     Follow service logs"
	@echo "  make stop     Stop all services"
	@echo "  make reset    Full reset (down -v, up, migrate, seed)"
	@echo "  make clean    Remove containers, volumes, and build artefacts"
	@echo ""

dev:
	docker compose up -d
	@echo ""
	@echo "  Services started:"
	@echo "  Frontend : http://localhost:3000"
	@echo "  API      : http://localhost:8000"
	@echo "  API docs : http://localhost:8000/docs"
	@echo "  Dagster  : http://localhost:3001"
	@echo ""
	@echo "  Login: leader@gcc.example / demo123"

seed:
	docker compose exec api python -m app.services.seed_service

migrate:
	docker compose exec api alembic upgrade head

test:
	docker compose exec api pytest tests/ -v --tb=short
	cd apps/web && pnpm type-check && pnpm lint

lint:
	docker compose exec api ruff check app/
	cd apps/web && pnpm lint

build:
	docker compose build

logs:
	docker compose logs -f

stop:
	docker compose stop

reset:
	docker compose down -v
	docker compose up -d
	@echo "Waiting 20s for services to be healthy..."
	sleep 20
	docker compose exec api alembic upgrade head
	docker compose exec api python -m app.services.seed_service
	@echo ""
	@echo "  Reset complete. Open http://localhost:3000"

clean:
	docker compose down -v --remove-orphans
	docker image prune -f
	find . -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	find apps/web -name ".next" -exec rm -rf {} + 2>/dev/null || true
	find apps/web -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	@echo "Clean complete."
