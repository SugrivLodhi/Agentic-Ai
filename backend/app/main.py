from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.core.dependencies import (
    get_product_repository,
    get_vector_search_provider,
    get_openai_client,
    get_graph_service
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize repositories, OpenAI client, Vector Search, and Graph DB on startup
    print("=== Starting Application Lifespan Lifecycle ===")
    try:
        repo = get_product_repository()
        vector = get_vector_search_provider()
        openai = get_openai_client()
        graph = get_graph_service()
        
        print("Initialising Qdrant Vector Database with product embeddings...")
        vector.initialize(repo.get_all(), openai)
        print("Vector Database fully initialized and ready.")

        print("Initialising Neo4j Graph Database with nodes and relations...")
        graph.seed_database(repo.get_all())
        print("Graph Database fully initialized and ready.")
    except Exception as e:
        print(f"CRITICAL: Lifespan database initialization failed: {e}")
        print("Proceeding. Ensure Docker containers are running.")
    
    yield
    print("=== Terminating Application Lifespan Lifecycle ===")
    try:
        graph = get_graph_service()
        graph.close()
        print("Graph Database connection closed.")
    except Exception as e:
        print(f"Error during graph shutdown: {e}")

app = FastAPI(
    title="AI Music Instrument Recommendation System API",
    description="Python FastAPI backend serving semantic vectors and graph-based recommendation rankings.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend client interactions
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the actual frontend URL (e.g. http://localhost:5173)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the endpoints router
app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "AI Music Instrument Recommendation System API",
        "documentation": "/docs"
    }
