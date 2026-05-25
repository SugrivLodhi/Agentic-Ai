"""AI-powered product recommendation assistant."""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductResponse
from app.schemas.recommend import RecommendRequest, RecommendResponse
from app.services.ai.openai_factory import create_chat_llm
from app.services.ai.qdrant_service import QdrantService

logger = logging.getLogger(__name__)


class RecommendService:
    def __init__(self) -> None:
        self._repo = ProductRepository()
        self._qdrant = QdrantService()
        self._settings = get_settings()

    async def recommend(self, session: AsyncSession, request: RecommendRequest) -> RecommendResponse:
        query = (
            f"Recommend instrument for {request.skill_level} player, "
            f"budget under {request.budget} INR, genre: {request.music_genre}"
        )

        product_ids: list[int] = []
        try:
            hits = self._qdrant.search(query, limit=10)
            product_ids = list(dict.fromkeys(h["product_id"] for h in hits if h.get("product_id")))
        except Exception as exc:
            logger.warning("Qdrant search failed, using catalog fallback: %s", exc)

        products = await self._repo.get_by_ids(session, product_ids) if product_ids else []

        filtered = [p for p in products if p.price <= request.budget]
        filtered.sort(key=lambda p: (p.rating, -p.price), reverse=True)
        top = filtered[:3]

        if not top:
            all_products, _ = await self._repo.get_all(session, limit=50)
            filtered = [p for p in all_products if p.price <= request.budget]
            filtered.sort(key=lambda p: p.rating, reverse=True)
            top = filtered[:3]

        recommendations = [ProductResponse.model_validate(p) for p in top]
        reasoning = self._generate_reasoning(request, recommendations)

        return RecommendResponse(recommendations=recommendations, reasoning=reasoning)

    def _generate_reasoning(self, request: RecommendRequest, products: list[ProductResponse]) -> str:
        if not products:
            return (
                f"No instruments found within ₹{request.budget:,.0f} for {request.skill_level} "
                f"{request.music_genre} players. Try increasing your budget."
            )

        if not self._settings.openai_api_key or not self._settings.use_openai_llm:
            names = ", ".join(p.name for p in products)
            return (
                f"For a {request.skill_level} player interested in {request.music_genre} "
                f"with a budget of ₹{request.budget:,.0f}, we recommend: {names}. "
                f"These picks match your genre and skill level based on our catalog."
            )

        llm = create_chat_llm(temperature=0.5)
        if llm is None:
            return self._local_reasoning(request, products)

        product_details = "\n".join(
            f"- {p.name} (₹{p.price}, {p.rating}★): {p.description[:150]}..."
            for p in products
        )
        prompt = f"""You are a music gear expert. Explain why these instruments are good recommendations.
Respond in {request.language}.

User profile:
- Budget: ₹{request.budget}
- Skill level: {request.skill_level}
- Genre: {request.music_genre}

Recommended products:
{product_details}

Write 2-3 paragraphs explaining the recommendations."""

        try:
            response = llm.invoke(prompt)
            return response.content
        except Exception:
            return self._local_reasoning(request, products)

    def _local_reasoning(self, request: RecommendRequest, products: list[ProductResponse]) -> str:
        names = ", ".join(p.name for p in products)
        return (
            f"For a **{request.skill_level}** player into **{request.music_genre}** "
            f"with a budget of **₹{request.budget:,.0f}**, these fit well: {names}. "
            f"Each pick matches your genre and price range — open any product for specs and audio preview."
        )
