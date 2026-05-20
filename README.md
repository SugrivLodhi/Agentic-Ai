# AI Recruitment Screening Platform

A production-grade, containerised SaaS platform for AI-powered candidate screening, resume parsing, and intelligent matching — built on FastAPI, Next.js, LangChain, Qdrant, and PostgreSQL.

---

## Architecture

```
                          ┌─────────────────────────────────────────────┐
                          │               NGINX (80 / 443)               │
                          │         Reverse Proxy + Rate Limiting        │
                          └──────┬───────────┬──────────────┬────────────┘
                                 │           │              │
                         /api/*  │    /ai/*  │       /  │
                                 ▼           ▼              ▼
                    ┌────────────────┐  ┌──────────┐  ┌──────────┐
                    │    Backend     │  │AI Service│  │ Frontend │
                    │  FastAPI:8000  │  │FastAPI   │  │ Next.js  │
                    │  (REST API)    │  │ :8001    │  │  :3000   │
                    └───────┬────────┘  └────┬─────┘  └──────────┘
                            │               │
            ┌───────────────┼───────────────┤
            │               │               │
            ▼               ▼               ▼
     ┌────────────┐  ┌────────────┐  ┌────────────┐
     │ PostgreSQL │  │   Redis 7  │  │   Qdrant   │
     │  (primary  │  │ (RQ queue  │  │  (vector   │
     │   store)   │  │  + cache)  │  │    DB)     │
     └────────────┘  └─────┬──────┘  └────────────┘
                           │
                    ┌──────┴──────┐
                    │  RQ Worker  │  ×2 replicas
                    │  (resume    │  (AI processing
                    │  pipeline)  │   jobs)
                    └─────────────┘

     ┌────────────┐  ┌──────────────┐
     │   MinIO    │  │ RQ Dashboard │
     │  (object   │  │   :9181      │
     │  storage)  │  └──────────────┘
     └────────────┘
```

---

## Services

| Service        | Technology                     | Internal Port | External (dev) |
|----------------|-------------------------------|---------------|----------------|
| `backend`      | FastAPI + SQLAlchemy + Alembic | 8000          | —              |
| `ai-service`   | FastAPI + LangChain + Qdrant   | 8001          | —              |
| `frontend`     | Next.js 14 (App Router)        | 3000          | —              |
| `postgres`     | PostgreSQL 16                  | 5432          | 5432           |
| `redis`        | Redis 7                        | 6379          | 6379           |
| `qdrant`       | Qdrant (vector DB)             | 6333 / 6334   | 6333 / 6334    |
| `minio`        | MinIO (S3-compatible)          | 9000 / 9001   | 9000 / 9001    |
| `nginx`        | Nginx (reverse proxy)          | 80 / 443      | 80 / 443       |
| `rq-worker`    | Python RQ (×2 replicas)        | —             | —              |
| `rq-dashboard` | RQ Dashboard                   | 9181          | 9181           |

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) ≥ 24
- [Docker Compose](https://docs.docker.com/compose/install/) ≥ 2.20 (included in Docker Desktop)
- [GNU Make](https://www.gnu.org/software/make/) (optional, for `make` shortcuts)
- An **OpenAI API key**

---

## Quick Start

### 1. Clone and configure environment

```bash
git clone https://github.com/your-org/recruit-ai-platform.git
cd recruit-ai-platform

# Copy the template and fill in real values
cp .env.example .env
```

Open `.env` in your editor and set at minimum:

```
POSTGRES_PASSWORD=<strong-password>
REDIS_PASSWORD=<strong-password>
JWT_SECRET_KEY=<random-32+-char-string>
APP_SECRET_KEY=<random-32+-char-string>
OPENAI_API_KEY=sk-...
QDRANT_API_KEY=<random-string>
MINIO_SECRET_KEY=<strong-password>
NEXTAUTH_SECRET=<random-string>
```

### 2. Start all services (development)

```bash
make dev
# or without make:
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

### 3. Run database migrations

```bash
make migrate
# or:
docker-compose exec backend alembic upgrade head
```

### 4. (Optional) Seed development data

```bash
make seed
```

---

## Service URLs

| Service              | URL                                          | Notes                        |
|----------------------|----------------------------------------------|------------------------------|
| Frontend             | http://localhost                             | Main application UI          |
| Backend API Docs     | http://localhost/api/v1/docs                 | Swagger UI                   |
| Backend ReDoc        | http://localhost/api/v1/redoc                | ReDoc UI                     |
| AI Service Docs      | http://localhost/ai/v1/docs                  | Swagger UI                   |
| RQ Dashboard         | http://localhost:9181                        | Job queue monitor            |
| MinIO Console        | http://localhost:9001                        | Object storage UI            |
| Qdrant Dashboard     | http://localhost:6333/dashboard              | Vector DB UI                 |
| Nginx Health         | http://localhost/nginx-health                | Load balancer health check   |
| Backend Health       | http://localhost/api/health                  | Service health check         |
| AI Service Health    | http://localhost/ai/health                   | Service health check         |

---

## Environment Variables

### Core Application

| Variable                    | Description                              | Default            |
|-----------------------------|------------------------------------------|--------------------|
| `APP_ENV`                   | Environment: `development` / `production`| `development`      |
| `APP_SECRET_KEY`            | Flask/FastAPI secret (min 32 chars)      | **change me**      |
| `DEBUG`                     | Enable debug mode                        | `false`            |

### Database

| Variable            | Description                 | Default               |
|---------------------|-----------------------------|-----------------------|
| `POSTGRES_USER`     | PostgreSQL username         | `recruit_user`        |
| `POSTGRES_PASSWORD` | PostgreSQL password         | **required**          |
| `POSTGRES_DB`       | Database name               | `recruitment_db`      |
| `DATABASE_URL`      | Full async connection string | auto-composed         |

### Authentication

| Variable                      | Description                | Default  |
|-------------------------------|----------------------------|----------|
| `JWT_SECRET_KEY`              | JWT signing key            | **required** |
| `JWT_ALGORITHM`               | JWT algorithm              | `HS256`  |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime      | `30`     |
| `REFRESH_TOKEN_EXPIRE_DAYS`   | Refresh token lifetime     | `7`      |

### AI / Vector DB

| Variable         | Description              | Default                 |
|------------------|--------------------------|-------------------------|
| `OPENAI_API_KEY` | OpenAI API key           | `sk-...` **required**   |
| `QDRANT_URL`     | Qdrant service URL       | `http://qdrant:6333`    |
| `QDRANT_API_KEY` | Qdrant authentication    | **required**            |

### Object Storage

| Variable           | Description             | Default       |
|--------------------|-------------------------|---------------|
| `MINIO_ENDPOINT`   | MinIO host:port         | `minio:9000`  |
| `MINIO_ACCESS_KEY` | MinIO root user         | `minioadmin`  |
| `MINIO_SECRET_KEY` | MinIO root password     | **required**  |
| `MINIO_BUCKET`     | Resume storage bucket   | `resumes`     |

---

## Development Workflow

### Hot reload

When started with `make dev`, all Python services use `uvicorn --reload` and Next.js uses `npm run dev` — code changes are reflected immediately without rebuilding containers.

### Running tests

```bash
make test           # Run all suites
make test-backend   # Backend only
make test-ai        # AI service only
```

### Linting & formatting

```bash
make lint     # ruff + mypy on all Python services
make format   # ruff format (auto-fix)
```

### Database migrations

```bash
# Generate a new migration after model changes
docker-compose exec backend alembic revision --autogenerate -m "add_column_x"

# Apply all pending migrations
make migrate

# Roll back one step
make migrate-down
```

### Useful shell shortcuts

```bash
make shell-backend   # bash inside backend container
make shell-db        # psql inside postgres container
make shell-ai        # bash inside ai-service container
make shell-redis     # redis-cli inside redis container
make logs-backend    # tail logs for a single service
```

---

## Production Deployment

### 1. Generate strong secrets

```bash
openssl rand -hex 32   # Use output for APP_SECRET_KEY, JWT_SECRET_KEY, etc.
```

### 2. Enable TLS

Place your certificates in `nginx/ssl/`:

```
nginx/ssl/fullchain.pem
nginx/ssl/privkey.pem
```

Then uncomment the HTTPS server block in `nginx/conf.d/default.conf`.

### 3. Set production environment

```bash
APP_ENV=production
DEBUG=false
```

### 4. Start services

```bash
docker-compose up -d
make migrate
```

### 5. Configure backups

- **PostgreSQL**: use `pg_dump` on a cron schedule, ship to S3/MinIO.
- **Qdrant**: enable snapshot scheduling via the Qdrant HTTP API.
- **MinIO**: enable versioning on the `resumes` bucket and replicate to a remote site.

---

## Project Structure

```
.
├── backend/                  # FastAPI main API service
│   ├── app/
│   │   ├── api/v1/           # Route handlers
│   │   ├── core/             # Config, security, logging
│   │   ├── db/               # SQLAlchemy models + Alembic
│   │   ├── schemas/          # Pydantic request/response models
│   │   └── services/         # Business logic layer
│   ├── tests/
│   ├── Dockerfile
│   └── .env
├── ai-service/               # FastAPI AI service
│   ├── app/
│   │   ├── api/v1/           # AI route handlers
│   │   ├── chains/           # LangChain chains & agents
│   │   ├── embeddings/       # Embedding & Qdrant logic
│   │   └── workers/          # RQ worker configuration
│   ├── tests/
│   ├── Dockerfile
│   └── .env
├── frontend/                 # Next.js 14 application
│   ├── src/
│   │   ├── app/              # App Router pages
│   │   ├── components/       # UI components
│   │   ├── hooks/            # React Query hooks
│   │   └── store/            # Redux slices
│   ├── Dockerfile
│   └── .env.local
├── nginx/
│   ├── nginx.conf            # Main Nginx config
│   ├── conf.d/default.conf   # Virtual host / upstream routing
│   ├── ssl/                  # TLS certificates (git-ignored)
│   └── logs/                 # Access + error logs (git-ignored)
├── infrastructure/
│   ├── postgres/init.sql     # Extensions + system tuning
│   └── qdrant/config.yaml    # Qdrant production settings
├── docker-compose.yml        # Production service definitions
├── docker-compose.dev.yml    # Development overrides
├── Makefile                  # Developer shortcuts
├── .env.example              # Environment variable template
└── .gitignore
```

---

## Contributing

1. Fork the repository and create a feature branch.
2. Run `make lint` and `make test` before opening a PR.
3. All API logic must live in hooks / services — never in components or route handlers directly.
4. Follow the existing folder structure strictly.

---

## License

MIT © Your Organization
