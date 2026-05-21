# Docker configuration

The main orchestration file is at the project root: [`../docker-compose.yml`](../docker-compose.yml)

## Services

| Service | Image / Build | Port |
|---------|--------------|------|
| frontend | `./frontend/Dockerfile` | 5173 → 80 |
| backend | `./backend/Dockerfile` | 8000 |
| postgres | postgres:16-alpine | 5432 |
| redis | redis:7-alpine | 6379 |
| qdrant | qdrant/qdrant:v1.12.1 | 6333 |

## Volumes

- `postgres_data` — PostgreSQL persistence
- `qdrant_data` — Vector store persistence

See [README.md](../README.md) for full setup instructions.
