from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import structlog

from app.core.config import settings
from app.prompts.interview_prompts import (
    BEHAVIORAL_QUESTIONS_PROMPT,
    SITUATIONAL_QUESTIONS_PROMPT,
    TECHNICAL_QUESTIONS_PROMPT,
    CULTURE_FIT_PROMPT,
)
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.qdrant_service import QdrantService

logger = structlog.get_logger(__name__)

QUESTION_SCHEMA = {
    "name": "generate_interview_questions",
    "description": "Generate a structured list of interview questions.",
    "parameters": {
        "type": "object",
        "properties": {
            "questions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string"},
                        "category": {"type": "string"},
                        "difficulty": {"type": "string", "enum": ["easy", "medium", "hard"]},
                        "rationale": {"type": "string"},
                        "sample_answer": {"type": "string"},
                        "follow_up": {"type": "string"},
                    },
                    "required": ["question", "category", "difficulty"],
                },
            }
        },
        "required": ["questions"],
    },
}


@dataclass
class GeneratedQuestion:
    question: str
    category: str
    difficulty: str
    rationale: str = ""
    sample_answer: str = ""
    follow_up: str = ""


class InterviewQuestionPipeline:
    """
    Generates tailored interview questions by combining:
    - Candidate resume context from Qdrant
    - Job description requirements
    - Category-specific prompt engineering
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

    async def generate_questions(
        self,
        candidate_id: str,
        job_id: str,
        org_id: str,
        categories: list[str],
        count_per_category: int = 3,
        job_description: str = "",
    ) -> list[GeneratedQuestion]:
        log = logger.bind(candidate_id=candidate_id, job_id=job_id)
        log.info("interview_generation_started", categories=categories)

        # 1. Retrieve candidate context
        candidate_context = await self._retrieve_candidate_context(
            candidate_id=candidate_id,
            job_id=job_id,
            org_id=org_id,
        )

        all_questions: list[GeneratedQuestion] = []

        for category in categories:
            try:
                questions = await self._generate_for_category(
                    category=category,
                    candidate_context=candidate_context,
                    job_description=job_description,
                    count=count_per_category,
                )
                all_questions.extend(questions)
                log.debug("category_questions_generated", category=category, count=len(questions))
            except Exception as exc:
                log.error("category_generation_failed", category=category, error=str(exc))

        log.info("interview_generation_complete", total_questions=len(all_questions))
        return all_questions

    # ── Internal methods ────────────────────────────────────

    async def _retrieve_candidate_context(
        self,
        candidate_id: str,
        job_id: str,
        org_id: str,
    ) -> str:
        """Fetch the most relevant resume chunks for this candidate."""
        query_text = "professional experience skills achievements background"
        query_vector = await self._embeddings.embed_query(query_text)

        collection = settings.resume_collection
        await self._qdrant.ensure_collection(collection)

        results = await self._qdrant.search_vectors(
            collection=collection,
            query_vector=query_vector,
            limit=6,
            filters={"candidate_id": candidate_id, "org_id": org_id},
            score_threshold=0.0,
        )

        if not results:
            return "No resume context available."

        context_parts = [
            f"[{(r.payload or {}).get('chunk_type', 'full').upper()}]\n{(r.payload or {}).get('text', '')}"
            for r in results
        ]
        return "\n\n---\n\n".join(context_parts)

    async def _generate_for_category(
        self,
        category: str,
        candidate_context: str,
        job_description: str,
        count: int,
    ) -> list[GeneratedQuestion]:
        category_lower = category.lower()

        if category_lower == "technical":
            prompt_template = TECHNICAL_QUESTIONS_PROMPT
        elif category_lower == "behavioral":
            prompt_template = BEHAVIORAL_QUESTIONS_PROMPT
        elif category_lower == "situational":
            prompt_template = SITUATIONAL_QUESTIONS_PROMPT
        elif category_lower in ("culture", "culture_fit"):
            prompt_template = CULTURE_FIT_PROMPT
        else:
            prompt_template = BEHAVIORAL_QUESTIONS_PROMPT

        prompt = prompt_template.format(
            candidate_context=candidate_context[:3000],
            job_description=job_description[:1500] or "Not provided.",
            count=count,
            category=category,
        )

        try:
            raw = await self._llm.structured_extraction(
                prompt="You are an expert HR interviewer. Generate targeted interview questions.",
                output_schema=QUESTION_SCHEMA,
                text=prompt,
            )
            return [
                GeneratedQuestion(
                    question=q.get("question", ""),
                    category=q.get("category", category),
                    difficulty=q.get("difficulty", "medium"),
                    rationale=q.get("rationale", ""),
                    sample_answer=q.get("sample_answer", ""),
                    follow_up=q.get("follow_up", ""),
                )
                for q in raw.get("questions", [])[:count]
            ]
        except Exception as exc:
            logger.error("structured_question_generation_failed", category=category, error=str(exc))
            return []
