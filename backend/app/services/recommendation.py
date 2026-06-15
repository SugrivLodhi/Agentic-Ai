from typing import List, Dict, Any
from app.repositories.product import ProductRepository
from app.vector_search.provider import VectorSearchProvider
from app.graph.service import GraphService
from app.services.ranking import RankingService
from app.openai.client import OpenAIClient
from app.schemas.recommendation import SearchResponseItem, UserPreferences, ChatMessage

class RecommendationService:
    def __init__(
        self,
        product_repository: ProductRepository,
        vector_search_provider: VectorSearchProvider,
        graph_service: GraphService,
        ranking_service: RankingService,
        openai_client: OpenAIClient
    ):
        self.repo = product_repository
        self.vector = vector_search_provider
        self.graph = graph_service
        self.ranking = ranking_service
        self.openai = openai_client

    def search_and_rank(self, query: str, limit: int = 5) -> List[SearchResponseItem]:
        """Core AI Search Pipeline: Query -> Embedding -> Vector Search -> Ranking -> Explanations."""
        # 1. Generate embedding for query
        query_vector = self.openai.get_embedding(query)
        
        # 2. Extract structured intent filters using LLM
        intent = self.openai.parse_search_query(query)
        
        # 3. Perform vector search over all products
        vector_matches = self.vector.search(query_vector, limit=15)
        
        scored_items = []
        budget = intent.get("budget")

        for pid, sim in vector_matches:
            product = self.repo.get_by_id(pid)
            if not product:
                continue

            # Soft budget filtering: if budget is specified, ignore products that exceed it significantly (e.g., > 20%)
            # This ensures we respect user budget while keeping recommendations open for close matches
            if budget and product.price > budget * 1.20:
                continue
                
            score = self.ranking.score_product(product, sim, intent)
            scored_items.append((product, score))

        # Sort by final ranked score descending
        scored_items.sort(key=lambda x: x[1], reverse=True)
        top_matches = scored_items[:limit]

        # 4. Generate AI explanations for top matches
        results = []
        for product, score in top_matches:
            explanation = self.openai.explain_recommendation(product.model_dump(), query)
            results.append(
                SearchResponseItem(
                    product=product,
                    score=score,
                    reason=explanation
                )
            )

        return results

    def recommend_by_preferences(self, prefs: UserPreferences, limit: int = 5) -> List[SearchResponseItem]:
        """Recommend items based on structured user preferences dashboard."""
        query_string = (
            f"Musical instrument for {prefs.genre} music, skill level {prefs.skill_level}, "
            f"within budget {prefs.budget} INR."
        )
        
        # Translate prefs schema to intent dictionary
        intent = {
            "genre": prefs.genre,
            "skill_level": prefs.skill_level,
            "budget": prefs.budget,
            "category": None,
            "brand": None
        }

        # 1. Vector Search
        query_vector = self.openai.get_embedding(query_string)
        vector_matches = self.vector.search(query_vector, limit=15)

        scored_items = []
        for pid, sim in vector_matches:
            product = self.repo.get_by_id(pid)
            if not product:
                continue

            # Strict budget check for recommendations dashboard
            if prefs.budget and product.price > prefs.budget:
                continue

            score = self.ranking.score_product(product, sim, intent)
            scored_items.append((product, score))

        scored_items.sort(key=lambda x: x[1], reverse=True)
        top_matches = scored_items[:limit]

        results = []
        for product, score in top_matches:
            explanation = self.openai.explain_recommendation(product.model_dump(), query_string)
            results.append(
                SearchResponseItem(
                    product=product,
                    score=score,
                    reason=explanation
                )
            )

        return results

    def chat_assistant(self, message: str, history: List[ChatMessage]) -> Dict[str, Any]:
        """Manage assistant conversation, extract recommended items and generate contextual responses."""
        # 1. Format catalog summary for GPT system prompt
        all_products = self.repo.get_all()
        summary_lines = []
        for p in all_products:
            # Keep it concise to save tokens and improve speed
            summary_lines.append(
                f"ID:{p.id}|{p.name}|{p.category}|{p.brand}|Price:{p.price} INR|Skill:{p.skill_level}|Genres:{','.join(p.genres)}"
            )
        catalog_summary = "\n".join(summary_lines[:52])

        # 2. Format message history for OpenAI client
        formatted_history = []
        for msg in history:
            formatted_history.append({"role": msg.role, "content": msg.content})

        # 3. Call Chat completions
        gpt_response = self.openai.chat_completion(message, formatted_history, catalog_summary)
        
        reply = gpt_response.get("reply", "")
        recommended_ids = gpt_response.get("recommended_product_ids", [])

        # 4. Resolve product details and write explanations for recommended IDs
        recommended_products = []
        for pid in recommended_ids:
            product = self.repo.get_by_id(int(pid))
            if not product:
                continue
            
            # Compute a dummy semantic similarity or run standard evaluation based on user message
            similarity = 0.8  # Default baseline similarity for direct suggestions
            intent = {"genre": None, "skill_level": None, "budget": None}
            score = self.ranking.score_product(product, similarity, intent)
            
            explanation = self.openai.explain_recommendation(product.model_dump(), message)
            recommended_products.append(
                SearchResponseItem(
                    product=product,
                    score=score,
                    reason=explanation
                )
            )

        return {
            "reply": reply,
            "recommended_products": recommended_products
        }
