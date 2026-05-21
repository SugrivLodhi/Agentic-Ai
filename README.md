# SoundForge AI

An AI-powered 3D musical instrument eCommerce demo platform. Browse instruments in interactive 3D, search semantically, chat with a RAG assistant, compare products, and get personalized recommendations.

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React, Vite, Tailwind CSS, React Three Fiber, Zustand, i18next |
| Backend | FastAPI, SQLAlchemy, Alembic, Pydantic |
| Databases | PostgreSQL, Qdrant, Redis |
| AI | LangChain, OpenAI, Sentence Transformers |

## Features

- **Product Catalog** — 10 dummy instruments (guitars, keyboard, drums, violin, mic, synth, tabla, harmonium)
- **3D Viewer** — Interactive GLB models with orbit controls (React Three Fiber)
- **AI RAG Chatbot** — LangChain retrieval chain + Qdrant vector search
- **Semantic Search** — Natural language product discovery
- **Product Comparison** — Side-by-side specs + AI summary
- **Recommendation Assistant** — Budget, skill level, genre-based suggestions
- **Audio Preview** — Waveform player (WaveSurfer.js)
- **Voice Search** — Web Speech API integration
- **Multilingual UI** — English / Hindi toggle

## Quick Start (Docker)

```bash
# 1. Clone and enter project
cd Agentic-Ai

# 2. Copy environment file
cp .env.example .env

# 3. (Optional) Add your OpenAI API key to .env for full AI responses
# OPENAI_API_KEY=sk-...

# 4. Start all services
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Qdrant Dashboard | http://localhost:6333/dashboard |
| PostgreSQL | localhost:5432 |

On first startup, the backend automatically runs migrations, seeds 10 products, and indexes embeddings in Qdrant.

## Local Development (without Docker)

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16, Redis 7, Qdrant running locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set env vars (or copy .env to backend/)
export DATABASE_URL=postgresql+asyncpg://soundforge:soundforge@localhost:5432/soundforge_db
export REDIS_URL=redis://localhost:6379/0
export QDRANT_URL=http://localhost:6333

# Run migrations
alembic upgrade head

# Seed data + index embeddings
python seed.py

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
echo "VITE_API_URL=http://localhost:8000" > .env.local
npm run dev
```

## Environment Variables

See [`.env.example`](.env.example) for all variables. Key ones:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI key for LLM + embeddings | (empty = local mode) |
| `USE_LOCAL_EMBEDDINGS` | Fallback to Sentence Transformers | `true` |
| `DATABASE_URL` | PostgreSQL connection string | docker internal URL |
| `QDRANT_URL` | Qdrant vector DB URL | `http://qdrant:6333` |
| `VITE_API_URL` | Frontend → Backend URL | `http://localhost:8000` |

> **Note:** Without `OPENAI_API_KEY`, the app uses local embeddings (all-MiniLM-L6-v2) and rule-based AI fallbacks. RAG retrieval still works; LLM responses are template-based.

## API Endpoints

### Products

| Method | Path | Description |
|--------|------|-------------|
| GET | `/products` | List products (filter by `category`, `search`) |
| GET | `/products/{id}` | Get product details |
| POST | `/products` | Create product |

### AI

| Method | Path | Description |
|--------|------|-------------|
| POST | `/chat` | RAG chatbot |
| POST | `/semantic-search` | Vector similarity search |
| POST | `/compare` | Compare two products |
| POST | `/recommend` | Personalized recommendations |

Interactive docs: http://localhost:8000/docs

## How RAG Works

```
User Question
     │
     ▼
EmbeddingService (OpenAI or Sentence Transformers)
     │
     ▼
Qdrant Vector Search ──► Top-K product chunks (description, specs, tags, reviews)
     │
     ▼
LangChain Retrieval Chain + ChatOpenAI
     │
     ▼
Contextual Answer + Source Citations
```

1. **Indexing** — On seed, each product is split into chunks (description, specs, tags, reviews) and embedded into Qdrant.
2. **Retrieval** — User queries are embedded and matched against stored vectors.
3. **Generation** — Retrieved chunks are passed as context to the LLM via LangChain's `create_retrieval_chain`.

## Database Migrations

```bash
# Inside backend container or local venv
alembic upgrade head          # Apply migrations
alembic revision --autogenerate -m "description"  # Create new migration
```

## Project Structure

```
Agentic-Ai/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # FastAPI route handlers
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── repositories/     # Data access layer
│   │   ├── services/         # Business logic
│   │   │   └── ai/           # RAG, search, compare, recommend
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── alembic/              # DB migrations
│   ├── seed.py               # Dummy data + Qdrant indexing
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/       # UI components
│   │   ├── pages/            # Route pages
│   │   ├── api/              # Axios client
│   │   └── store/            # Zustand state
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## Docker Commands

```bash
docker compose up --build          # Start all services
docker compose up -d               # Detached mode
docker compose down                # Stop services
docker compose down -v             # Stop + remove volumes
docker compose logs -f backend     # Tail backend logs
docker compose exec backend python seed.py  # Re-seed manually
```

## License

Demo project for educational purposes.
