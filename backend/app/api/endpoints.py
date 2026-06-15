from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional, Dict, Any
from app.models.product import Product
from app.schemas.recommendation import (
    SearchRequest, SearchResponseItem,
    ChatRequest, ChatResponse,
    RecommendRequest
)
from app.core.dependencies import (
    get_product_repository,
    get_vector_search_provider,
    get_graph_service,
    get_openai_client,
    get_recommendation_service
)
from app.repositories.product import ProductRepository
from app.vector_search.provider import InMemoryVectorSearchProvider
from app.graph.service import GraphService
from app.openai.client import OpenAIClient
from app.services.recommendation import RecommendationService

router = APIRouter()

@router.post("/ai/search", response_model=List[SearchResponseItem])
def ai_search(
    request: SearchRequest,
    service: RecommendationService = Depends(get_recommendation_service)
):
    """Perform hybrid vector and graph ranking search, returning products with AI explanations."""
    try:
        return service.search_and_rank(request.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search pipeline failed: {str(e)}")

@router.post("/ai/recommend", response_model=List[SearchResponseItem])
def ai_recommend(
    request: RecommendRequest,
    service: RecommendationService = Depends(get_recommendation_service)
):
    """Rank products matching the provided user preferences and generate explanations."""
    try:
        return service.recommend_by_preferences(request.user_preferences)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recommendation pipeline failed: {str(e)}")

@router.post("/ai/chat", response_model=ChatResponse)
def ai_chat(
    request: ChatRequest,
    service: RecommendationService = Depends(get_recommendation_service)
):
    """Converse with the shopping assistant. Returns a reply and relevant catalog suggestions."""
    try:
        res = service.chat_assistant(request.message, request.history)
        return ChatResponse(
            reply=res["reply"],
            recommended_products=res["recommended_products"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat assistant failed: {str(e)}")

@router.get("/products", response_model=List[Product])
def get_products(
    category: Optional[str] = None,
    brand: Optional[str] = None,
    skill_level: Optional[str] = None,
    repo: ProductRepository = Depends(get_product_repository)
):
    """List products with optional filtering."""
    products = repo.get_all()
    if category:
        products = [p for p in products if p.category.lower() == category.lower()]
    if brand:
        products = [p for p in products if p.brand.lower() == brand.lower()]
    if skill_level:
        products = [p for p in products if p.skill_level.lower() == skill_level.lower()]
    return products

@router.get("/products/{id}", response_model=Product)
def get_product_by_id(
    id: int,
    repo: ProductRepository = Depends(get_product_repository)
):
    """Retrieve details for a single product."""
    product = repo.get_by_id(id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.get("/products/{id}/accessories", response_model=List[Product])
def get_product_accessories(
    id: int,
    graph: GraphService = Depends(get_graph_service)
):
    """Retrieve complementary accessories for this product using the graph layer."""
    return graph.get_accessories(id)

@router.get("/products/{id}/related", response_model=List[Product])
def get_product_related(
    id: int,
    graph: GraphService = Depends(get_graph_service)
):
    """Retrieve similar products in the graph layer."""
    return graph.get_related_products(id)

@router.get("/products/{id}/summary")
def get_product_summary(
    id: int,
    repo: ProductRepository = Depends(get_product_repository),
    openai: OpenAIClient = Depends(get_openai_client)
):
    """Generate a catchy AI summary highlight for a product details sheet."""
    product = repo.get_by_id(id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    prompt = (
        f"Write an engaging, persuasive single-sentence summary (max 20 words) "
        f"for this music store product: {product.name} ({product.category}) by {product.brand}. "
        f"Description: {product.description}"
    )
    
    try:
        response = openai.client.chat.completions.create(
            model=openai.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0.7
        )
        summary = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error generating product summary: {e}")
        summary = product.description[:120] + "..."
        
    return {"summary": summary}
