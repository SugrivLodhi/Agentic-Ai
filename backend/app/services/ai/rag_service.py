"""RAG pipeline for conversational product Q&A."""

from __future__ import annotations

import asyncio
import logging

from langchain_core.documents import Document
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.retrievers import BaseRetriever
from pydantic import Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.product import Product
from app.services.ai.local_chat import build_catalog_answer
from app.services.ai.openai_factory import create_chat_llm
from app.services.ai.product_context import gather_product_context
from app.services.ai.qdrant_service import QdrantService

logger = logging.getLogger(__name__)


class QdrantRetriever(BaseRetriever):
    """Custom LangChain retriever backed by Qdrant vector search."""

    qdrant: QdrantService = Field(default_factory=QdrantService)
    k: int = 8

    class Config:
        arbitrary_types_allowed = True

    def _get_relevant_documents(self, query: str) -> list[Document]:
        hits = self.qdrant.search(query, limit=self.k)
        return [
            Document(
                page_content=hit["text"],
                metadata={
                    "product_id": hit["product_id"],
                    "product_name": hit["product_name"],
                    "chunk_type": hit["chunk_type"],
                    "score": hit["score"],
                },
            )
            for hit in hits
        ]

    async def _aget_relevant_documents(self, query: str) -> list[Document]:
        return self._get_relevant_documents(query)


class RAGService:
    """Retrieval-augmented generation with product-aware conversational context."""

    SYSTEM_PROMPT = """You are SoundForge AI — a friendly, knowledgeable musical instrument shopping assistant.
Think of yourself like a helpful in-store expert who remembers what the customer is looking at.

You receive:
- CURRENT PRODUCT: what the user is viewing or asking about (when available)
- RELATED PRODUCTS: alternatives, comparisons, or items mentioned in the conversation
- RETRIEVED SNIPPETS: extra catalog details from semantic search

Rules:
- Answer ONLY using facts from the provided product context. Never invent prices, specs, or ratings.
- When the user says "this", "it", or "current one", mean the CURRENT PRODUCT.
- For comparisons, cite exact prices (₹), ratings, brands, and concrete spec differences.
- When discussing multiple products, name each one clearly.
- If the user asks about something not in context, say so and suggest the closest match from context.
- Keep replies conversational and concise (2–4 short paragraphs). Use bullet points for comparisons.
- Respond in {language}."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._qdrant = QdrantService()
        self._retriever = QdrantRetriever(qdrant=self._qdrant, k=8)

    async def ask(
        self,
        session: AsyncSession,
        question: str,
        *,
        history: list | None = None,
        language: str = "en",
        product_id: int | None = None,
        context_product_ids: list[int] | None = None,
    ) -> tuple[str, list[dict]]:
        docs = self._retriever._get_relevant_documents(question)
        retrieved_ids = [d.metadata.get("product_id") for d in docs if d.metadata.get("product_id")]

        related_products, focus_name = await gather_product_context(
            session,
            question=question,
            product_id=product_id,
            context_product_ids=context_product_ids,
            retrieved_product_ids=retrieved_ids,
        )

        focus_product = next((p for p in related_products if p.id == product_id), None) if product_id else None
        catalog_context = "\n\n".join(
            block
            for block in [
                *(self._product_blocks(related_products, product_id)),
                self._snippet_block(docs),
            ]
            if block
        )
        sources = self._build_sources(docs, related_products)

        if not self._settings.openai_api_key or not self._settings.use_openai_llm:
            return (
                build_catalog_answer(
                    question,
                    docs,
                    focus_product=focus_product,
                    related_products=related_products,
                ),
                sources,
            )

        llm = create_chat_llm(temperature=0.35)
        if llm is None:
            return (
                build_catalog_answer(
                    question,
                    docs,
                    focus_product=focus_product,
                    related_products=related_products,
                ),
                sources,
            )

        messages = self._build_messages(
            question=question,
            catalog_context=catalog_context or "No product data available.",
            history=history or [],
            language=language,
            focus_name=focus_name,
        )

        try:
            response = await asyncio.to_thread(llm.invoke, messages)
            return response.content, sources
        except Exception as exc:
            logger.debug("OpenAI chat failed, using catalog answer: %s", exc)
            return (
                build_catalog_answer(
                    question,
                    docs,
                    focus_product=focus_product,
                    related_products=related_products,
                ),
                sources,
            )

    def _product_blocks(self, products: list[Product], focus_id: int | None) -> list[str]:
        from app.services.ai.product_context import format_product_block

        blocks: list[str] = []
        for product in products:
            if product.id == focus_id:
                blocks.insert(
                    0,
                    format_product_block(
                        product,
                        label="CURRENT PRODUCT (user is viewing / asking about this)",
                    ),
                )
            else:
                blocks.append(format_product_block(product, label=f"RELATED — {product.name}"))
        return blocks

    def _snippet_block(self, docs: list[Document]) -> str:
        if not docs:
            return ""
        snippets = []
        seen: set[int] = set()
        for doc in docs[:6]:
            pid = doc.metadata.get("product_id")
            if pid in seen:
                continue
            seen.add(pid)
            name = doc.metadata.get("product_name", "Product")
            snippets.append(f"[{name}] {doc.page_content[:300]}")
        return "RETRIEVED SNIPPETS:\n" + "\n".join(snippets) if snippets else ""

    def _build_messages(
        self,
        *,
        question: str,
        catalog_context: str,
        history: list,
        language: str,
        focus_name: str | None,
    ) -> list:
        focus_note = (
            f"The user is currently focused on: {focus_name}.\n\n" if focus_name else ""
        )
        messages: list = [
            SystemMessage(content=self.SYSTEM_PROMPT.format(language=language)),
            SystemMessage(
                content=f"{focus_note}PRODUCT CATALOG CONTEXT:\n{catalog_context}"
            ),
        ]

        for msg in history[-8:]:
            role = getattr(msg, "role", None) or (msg.get("role") if isinstance(msg, dict) else None)
            content = getattr(msg, "content", None) or (msg.get("content") if isinstance(msg, dict) else "")
            if not content:
                continue
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))

        messages.append(HumanMessage(content=question))
        return messages

    def _build_sources(self, docs: list[Document], products: list[Product]) -> list[dict]:
        if products:
            return [self._product_source(product) for product in products[:6]]

        sources = []
        seen: set[int] = set()
        for doc in docs:
            pid = doc.metadata.get("product_id")
            if pid in seen:
                continue
            seen.add(pid)
            sources.append(
                {
                    "product_id": pid,
                    "product_name": doc.metadata.get("product_name"),
                    "chunk_type": doc.metadata.get("chunk_type"),
                    "snippet": doc.page_content[:250],
                    "price": None,
                    "rating": None,
                    "brand": None,
                    "image": None,
                    "category": None,
                }
            )
        return sources[:6]

    def _product_source(self, product: Product) -> dict:
        return {
            "product_id": product.id,
            "product_name": product.name,
            "chunk_type": "catalog",
            "snippet": product.description[:250],
            "price": product.price,
            "rating": product.rating,
            "brand": product.brand,
            "image": product.images[0] if product.images else None,
            "category": product.category.name if product.category else None,
        }
