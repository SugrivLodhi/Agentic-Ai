# ─────────────────────────────────────────────────────────────
# AI Recruitment Screening Platform — Development Makefile
# ─────────────────────────────────────────────────────────────

.PHONY: help up dev down build rebuild logs ps \
        migrate seed shell-backend shell-db shell-ai \
        test test-backend test-ai \
        lint lint-backend lint-ai \
        clean clean-volumes format

COMPOSE        = docker-compose
COMPOSE_DEV    = docker-compose -f docker-compose.yml -f docker-compose.dev.yml
POSTGRES_USER ?= recruit_user
POSTGRES_DB   ?= recruitment_db

# ── Default target ────────────────────────────────────────────
help:
	@echo ""
	@echo "  AI Recruitment Platform — Available Commands"
	@echo "  ─────────────────────────────────────────────"
	@echo "  make up             Start all services (production mode)"
	@echo "  make dev            Start all services (dev, hot-reload)"
	@echo "  make down           Stop all services"
	@echo "  make build          Build Docker images (uses cache)"
	@echo "  make rebuild        Build Docker images (no cache)"
	@echo "  make logs           Tail logs from all services"
	@echo "  make ps             Show running containers"
	@echo ""
	@echo "  make migrate        Run Alembic DB migrations"
	@echo "  make seed           Seed development data"
	@echo ""
	@echo "  make test           Run all test suites"
	@echo "  make test-backend   Run backend unit tests"
	@echo "  make test-ai        Run AI service unit tests"
	@echo ""
	@echo "  make lint           Lint all Python services"
	@echo "  make lint-backend   Lint backend only"
	@echo "  make lint-ai        Lint AI service only"
	@echo "  make format         Auto-format all Python code"
	@echo ""
	@echo "  make shell-backend  Open shell in backend container"
	@echo "  make shell-db       Open psql in postgres container"
	@echo "  make shell-ai       Open shell in ai-service container"
	@echo ""
	@echo "  make clean          Remove containers + local images"
	@echo "  make clean-volumes  Remove containers + ALL volumes (⚠ data loss)"
	@echo ""

# ── Service lifecycle ─────────────────────────────────────────
up:
	$(COMPOSE) up -d
	@echo "✓  All services started. API → http://localhost/api/v1/docs"

dev:
	$(COMPOSE_DEV) up

down:
	$(COMPOSE) down

build:
	$(COMPOSE) build

rebuild:
	$(COMPOSE) build --no-cache

logs:
	$(COMPOSE) logs -f

logs-%:
	$(COMPOSE) logs -f $*

ps:
	$(COMPOSE) ps

# ── Database ──────────────────────────────────────────────────
migrate:
	$(COMPOSE) exec backend alembic upgrade head

migrate-down:
	$(COMPOSE) exec backend alembic downgrade -1

migrate-history:
	$(COMPOSE) exec backend alembic history --verbose

seed:
	$(COMPOSE) exec backend python -m app.db.seed

# ── Testing ───────────────────────────────────────────────────
test: test-backend test-ai

test-backend:
	$(COMPOSE) exec backend pytest tests/ -v --tb=short

test-ai:
	$(COMPOSE) exec ai-service pytest tests/ -v --tb=short

# ── Linting & Formatting ──────────────────────────────────────
lint: lint-backend lint-ai

lint-backend:
	$(COMPOSE) exec backend ruff check app/ tests/
	$(COMPOSE) exec backend mypy app/

lint-ai:
	$(COMPOSE) exec ai-service ruff check app/ tests/
	$(COMPOSE) exec ai-service mypy app/

format:
	$(COMPOSE) exec backend ruff format app/ tests/
	$(COMPOSE) exec ai-service ruff format app/ tests/

# ── Interactive shells ────────────────────────────────────────
shell-backend:
	$(COMPOSE) exec backend /bin/bash

shell-ai:
	$(COMPOSE) exec ai-service /bin/bash

shell-db:
	$(COMPOSE) exec postgres psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)

shell-redis:
	$(COMPOSE) exec redis redis-cli -a $$REDIS_PASSWORD

# ── Cleanup ───────────────────────────────────────────────────
clean:
	$(COMPOSE) down --rmi local

clean-volumes:
	@echo "⚠  This will permanently delete all database and storage volumes!"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ]
	$(COMPOSE) down -v --rmi local
