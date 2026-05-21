# Architecture Overview

## Clean Architecture Layers

```
┌─────────────────────────────────────────────┐
│              Frontend (React)               │
│  Pages → Components → API Client → Zustand  │
└─────────────────────┬───────────────────────┘
                      │ HTTP/JSON
┌─────────────────────▼───────────────────────┐
│           API Layer (FastAPI Routes)        │
└─────────────────────┬───────────────────────┘
                      │
┌─────────────────────▼───────────────────────┐
│          Service Layer (Business Logic)     │
│  ProductService │ ChatService │ SearchSvc   │
└─────────────────────┬───────────────────────┘
                      │
┌─────────────────────▼───────────────────────┐
│       Repository Layer (Data Access)        │
└──────────┬──────────────────────┬───────────┘
           │                      │
    ┌──────▼──────┐        ┌──────▼──────┐
    │ PostgreSQL  │        │   Qdrant    │
    │  (products) │        │ (embeddings)│
    └─────────────┘        └─────────────┘
                                  │
                           ┌──────▼──────┐
                           │    Redis    │
                           │   (cache)   │
                           └─────────────┘
```

## Database Schema

- **categories** — Product categories (guitars, keyboards, etc.)
- **products** — Full product catalog with JSONB specs, arrays for tags/images
- **product_reviews** — Customer reviews linked to products
- **product_embeddings** — Metadata tracking Qdrant point IDs per chunk

## AI Pipeline

### Embedding Indexing (seed.py)
Each product generates 3+ vector chunks stored in Qdrant with metadata payload.

### Semantic Search
Query → embed → Qdrant cosine search → deduplicate by product → return ranked results.

### RAG Chat
Query → QdrantRetriever → LangChain create_retrieval_chain → LLM response with sources.

### Comparison
Fetch both products → diff specs → LLM generates narrative comparison.

### Recommendations
Build profile query → vector search → filter by budget → LLM explains picks.
