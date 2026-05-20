from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, AsyncGenerator

import structlog
from qdrant_client.models import ScoredPoint

from app.core.config import settings
from app.prompts.rag_prompts import (
    ANSWER_WITH_CITATIONS_PROMPT,
    QUERY_EXPANSION_PROMPT,
    RAG_SYSTEM_PROMPT,
)
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.qdrant_service import QdrantService

logger = structlog.get_logger(__name__)


# ── Data models ─────────────────────────────────────────────

@dataclass
class RetrievedChunk:
    point_id: str
    text: str
    score: float
    candidate_id: str
    chunk_type: str
    resume_id: str
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class RAGResponse:
    answer: str
    sources: list[dict[str, Any]]
    confidence: float
    token_usage: dict[str, int]
    query_variations: list[str] = field(default_factory=list)


class RAGPipeline:
    """
    RAG pipeline for AI recruiter assistant:
    1. Multi-query retrieval (3 query variations for better recall)
    2. Hybrid semantic search
    3. Re-ranking with score-based selection
    4. Context window assembly
    5. LLM generation with source citations
    6. Streaming support
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        qdrant_service: QdrantService,
        llm_service: LLMService,
    ) -> None:
        self._embeddings = embedding_service
        self._qdrant = qdrant_service
        self._llm = llm_service

    async def query(
        self,
        question: str,
        org_id: str,
        job_id: str | None = None,
        conversation_history: list[dict[str, str]] | None = None,
        stream: bool = False,
    ) -> RAGResponse | AsyncGenerator[str, None]:
        if stream:
            return self.stream_query(question, org_id, job_id, conversation_history or [])
        return await self._run_rag(question, org_id, job_id, conversation_history or [])

    async def stream_query(
        self,
        question: str,
        org_id: str,
        job_id: str | None = None,
        conversation_history: list[dict[str, str]] | None = None,
    ) -> AsyncGenerator[str, None]:
        conversation_history = conversation_history or []
        chunks = await self._retrieve_context(question, org_id, job_id)
        chunks = self._rerank_results(question, chunks)
        context = self._build_context_window(chunks)
        messages = self._build_prompt(question, context, conversation_history)

        async for token in self._llm.stream_completion(messages):
            yield token

    # ── Internal pipeline ───────────────────────────────────

    async def _run_rag(
        self,
        question: str,
        org_id: str,
        job_id: str | None,
        history: list[dict[str, str]],
    ) -> RAGResponse:
        log = logger.bind(org_id=org_id, job_id=job_id)
        log.info("rag_query_started", question_preview=question[:100])

        # Multi-query retrieval
        query_variations = await self._generate_query_variations(question)
        log.debug("query_variations_generated", count=len(query_variations))

        all_chunks = await self._retrieve_context(question, org_id, job_id, k=8)

        # Additional retrieval for variations
        variation_tasks = [
            self._retrieve_context(q, org_id, job_id, k=4)
            for q in query_variations
        ]
        variation_results = await asyncio.gather(*variation_tasks, return_exceptions=True)

        for res in variation_results:
            if isinstance(res, list):
                all_chunks.extend(res)

        # Deduplicate by point_id
        seen_ids: set[str] = set()
        unique_chunks: list[RetrievedChunk] = []
        for chunk in all_chunks:
            if chunk.point_id not in seen_ids:
                seen_ids.add(chunk.point_id)
                unique_chunks.append(chunk)

        # Rerank and trim
        ranked = self._rerank_results(question, unique_chunks)[:10]
        context = self._build_context_window(ranked, max_tokens=settings.MAX_CONTEXT_TOKENS)
        messages = self._build_prompt(question, context, history)

        raw_answer = await self._llm.chat_completion(messages, max_tokens=1024, temperature=0.3)

        sources = [
            {
                "point_id": c.point_id,
                "candidate_id": c.candidate_id,
                "resume_id": c.resume_id,
                "chunk_type": c.chunk_type,
                "score": round(c.score, 4),
                "excerpt": c.text[:200],
            }
            for c in ranked[:5]
        ]

        avg_score = sum(c.score for c in ranked) / len(ranked) if ranked else 0.0
        response = RAGResponse(
            answer=raw_answer,
            sources=sources,
            confidence=round(avg_score, 3),
            token_usage={"prompt": self._llm.get_token_count(context), "estimated": True},
            query_variations=query_variations,
        )
        log.info("rag_query_complete", sources_count=len(sources), confidence=response.confidence)
        return response

    async def _generate_query_variations(self, question: str) -> list[str]:
        """Generate 3 alternative query phrasings for multi-query retrieval."""
        try:
            prompt = QUERY_EXPANSION_PROMPT.format(question=question)
            raw = await self._llm.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.7,
            )
            lines = [line.strip("- •1234567890. ").strip() for line in raw.strip().split("\n") if line.strip()]
            return lines[:3]
        except Exception as exc:
            logger.warning("query_variation_failed", error=str(exc))
            return []

    async def _retrieve_context(
        self,
        query: str,
        org_id: str,
        job_id: str | None,
        k: int = 10,
    ) -> list[RetrievedChunk]:
        query_vector = await self._embeddings.embed_query(query)
        filters: dict[str, Any] = {"org_id": org_id}
        if job_id:
            filters["job_id"] = job_id

        collection = settings.resume_collection
        results = await self._qdrant.hybrid_search(
            collection=collection,
            query_vector=query_vector,
            filters=filters,
            limit=k,
        )
        return [self._scored_point_to_chunk(p) for p in results]

    def _rerank_results(
        self,
        query: str,
        chunks: list[RetrievedChunk],
    ) -> list[RetrievedChunk]:
        """
        Score-based re-ranking: boosts chunks that contain query keywords.
        In production, replace with a cross-encoder model.
        """
        query_words = set(query.lower().split())

        def rerank_score(chunk: RetrievedChunk) -> float:
            text_words = set(chunk.text.lower().split())
            overlap = len(query_words & text_words) / (len(query_words) + 1)
            # 70% vector score + 30% keyword overlap
            return 0.7 * chunk.score + 0.3 * overlap

        return sorted(chunks, key=rerank_score, reverse=True)

    def _build_context_window(
        self,
        chunks: list[RetrievedChunk],
        max_tokens: int | None = None,
    ) -> str:
        max_tokens = max_tokens or settings.MAX_CONTEXT_TOKENS
        lines: list[str] = []
        token_count = 0

        for i, chunk in enumerate(chunks):
            chunk_tokens = len(chunk.text.split())  # rough estimate
            if token_count + chunk_tokens > max_tokens:
                break
            header = f"[Source {i + 1} | Candidate: {chunk.candidate_id} | Type: {chunk.chunk_type} | Score: {chunk.score:.3f}]"
            lines.append(f"{header}\n{chunk.text}")
            token_count += chunk_tokens

        return "\n\n---\n\n".join(lines)

    def _build_prompt(
        self,
        question: str,
        context: str,
        history: list[dict[str, str]],
    ) -> list[dict[str, str]]:
        messages: list[dict[str, str]] = [{"role": "system", "content": RAG_SYSTEM_PROMPT}]

        # Add trimmed conversation history (last 6 turns)
        for turn in history[-6:]:
            messages.append({"role": turn.get("role", "user"), "content": turn.get("content", "")})

        user_message = ANSWER_WITH_CITATIONS_PROMPT.format(
            context=context,
            question=question,
        )
        messages.append({"role": "user", "content": user_message})
        return messages

    # ── Helpers ─────────────────────────────────────────────

    @staticmethod
    def _scored_point_to_chunk(point: ScoredPoint) -> RetrievedChunk:
        payload = point.payload or {}
        return RetrievedChunk(
            point_id=str(point.id),
            text=payload.get("text", ""),
            score=point.score,
            candidate_id=payload.get("candidate_id", ""),
            chunk_type=payload.get("chunk_type", "full"),
            resume_id=payload.get("resume_id", ""),
            payload=payload,
        )
