from app.repositories.product import ProductRepository
from app.openai.client import OpenAIClient
from app.vector_search.qdrant_provider import QdrantVectorSearchProvider
from app.graph.neo4j_provider import Neo4jGraphService
from app.services.ranking import RankingService
from app.services.recommendation import RecommendationService

# Global singletons
_product_repository = ProductRepository()
_openai_client = OpenAIClient()
_vector_search_provider = QdrantVectorSearchProvider()
_graph_service = Neo4jGraphService()
_ranking_service = RankingService()
_recommendation_service = RecommendationService(
    _product_repository,
    _vector_search_provider,
    _graph_service,
    _ranking_service,
    _openai_client
)

def get_product_repository() -> ProductRepository:
    return _product_repository

def get_openai_client() -> OpenAIClient:
    return _openai_client

def get_vector_search_provider() -> InMemoryVectorSearchProvider:
    return _vector_search_provider

def get_graph_service() -> InMemoryGraphService:
    return _graph_service

def get_ranking_service() -> RankingService:
    return _ranking_service

def get_recommendation_service() -> RecommendationService:
    return _recommendation_service
