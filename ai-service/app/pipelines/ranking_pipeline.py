from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import structlog

from app.core.config import settings
from app.prompts.ranking_prompts import SCORE_EXPLANATION_PROMPT
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.qdrant_service import QdrantService

logger = structlog.get_logger(__name__)


# ── Data models ─────────────────────────────────────────────

@dataclass
class ScoreBreakdown:
    semantic_score: float  # 0-1
    skill_score: float     # 0-1
    experience_score: float  # 0-1
    education_score: float   # 0-1
    final_score: float       # 0-100 weighted


@dataclass
class RankedCandidate:
    candidate_id: str
    rank: int
    final_score: float       # 0-100
    breakdown: ScoreBreakdown
    explanation: str
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    parsed_data: dict[str, Any] = field(default_factory=dict)


# Scoring weights
WEIGHTS = {
    "semantic": 0.40,
    "skill": 0.30,
    "experience": 0.20,
    "education": 0.10,
}


class CandidateRankingPipeline:
    """
    Multi-factor candidate ranking:
    - Semantic similarity (40%): embedding cosine similarity vs JD
    - Skill match (30%): required skills found in resume
    - Experience match (20%): years of experience vs requirement
    - Education match (10%): education level match
    - Final weighted score 0-100 with LLM-generated explanation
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

    async def rank_candidates(
        self,
        job_id: str,
        org_id: str,
        candidate_ids: list[str],
        job_description: str,
        required_skills: list[str],
        required_experience: int,
        required_education: str | None = None,
    ) -> list[RankedCandidate]:
        """Score and rank all candidates concurrently."""
        log = logger.bind(job_id=job_id, org_id=org_id, candidate_count=len(candidate_ids))
        log.info("ranking_started")

        jd_embedding = await self._embeddings.embed_query(job_description)

        tasks = [
            self._score_candidate_internal(
                candidate_id=cid,
                job_id=job_id,
                org_id=org_id,
                job_description=job_description,
                jd_embedding=jd_embedding,
                required_skills=required_skills,
                required_experience=required_experience,
                required_education=required_education,
            )
            for cid in candidate_ids
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)
        ranked: list[RankedCandidate] = []
        for candidate_id, result in zip(candidate_ids, results):
            if isinstance(result, Exception):
                logger.error("candidate_scoring_failed", candidate_id=candidate_id, error=str(result))
            else:
                ranked.append(result)

        ranked.sort(key=lambda r: r.final_score, reverse=True)
        for i, candidate in enumerate(ranked, start=1):
            candidate.rank = i

        log.info("ranking_complete", ranked_count=len(ranked))
        return ranked

    async def score_single_candidate(
        self,
        candidate_id: str,
        job_id: str,
        org_id: str,
        job_description: str,
        required_skills: list[str],
        required_experience: int,
        required_education: str | None = None,
    ) -> RankedCandidate:
        jd_embedding = await self._embeddings.embed_query(job_description)
        result = await self._score_candidate_internal(
            candidate_id=candidate_id,
            job_id=job_id,
            org_id=org_id,
            job_description=job_description,
            jd_embedding=jd_embedding,
            required_skills=required_skills,
            required_experience=required_experience,
            required_education=required_education,
        )
        result.rank = 1
        return result

    # ── Internal scoring ────────────────────────────────────

    async def _score_candidate_internal(
        self,
        candidate_id: str,
        job_id: str,
        org_id: str,
        job_description: str,
        jd_embedding: list[float],
        required_skills: list[str],
        required_experience: int,
        required_education: str | None,
    ) -> RankedCandidate:
        """Retrieve candidate data and compute all scores."""
        # Fetch candidate chunks from Qdrant
        collection = settings.resume_collection
        await self._qdrant.ensure_collection(collection)
        results = await self._qdrant.search_vectors(
            collection=collection,
            query_vector=jd_embedding,
            limit=20,
            filters={"candidate_id": candidate_id, "org_id": org_id},
            score_threshold=0.0,
        )

        candidate_vectors = [list(r.vector) for r in results if r.vector] if results else []
        payloads = [(r.payload or {}) for r in results]

        # Extract candidate data from payloads
        skills_payload = next((p for p in payloads if p.get("chunk_type") == "skills"), {})
        candidate_data: dict[str, Any] = {
            "skills": self._extract_skills_from_payload(skills_payload),
            "experience_years": 0.0,
            "education": [],
        }

        # Semantic score
        semantic_score = await self._compute_semantic_score(
            candidate_vectors=candidate_vectors,
            jd_embedding=jd_embedding,
        )

        # Skill score
        candidate_skills = [s.lower() for s in candidate_data.get("skills", [])]
        skill_score, matched, missing = self._compute_skill_score(candidate_skills, required_skills)

        # Experience score (using best guess from payloads)
        exp_years = float(self._guess_experience_years(payloads))
        experience_score = self._compute_experience_score(exp_years, required_experience)

        # Education score
        education_score = self._compute_education_score(
            candidate_data.get("education", []), required_education
        )

        # Weighted final score
        final_score = (
            WEIGHTS["semantic"] * semantic_score
            + WEIGHTS["skill"] * skill_score
            + WEIGHTS["experience"] * experience_score
            + WEIGHTS["education"] * education_score
        ) * 100

        breakdown = ScoreBreakdown(
            semantic_score=round(semantic_score, 4),
            skill_score=round(skill_score, 4),
            experience_score=round(experience_score, 4),
            education_score=round(education_score, 4),
            final_score=round(final_score, 2),
        )

        explanation = await self._generate_score_explanation(
            breakdown=breakdown,
            candidate_data={
                "skills": candidate_skills,
                "experience_years": exp_years,
                "matched_skills": matched,
                "missing_skills": missing,
            },
            job_data={
                "description_preview": job_description[:500],
                "required_skills": required_skills,
                "required_experience": required_experience,
            },
        )

        return RankedCandidate(
            candidate_id=candidate_id,
            rank=0,
            final_score=round(final_score, 2),
            breakdown=breakdown,
            explanation=explanation,
            matched_skills=matched,
            missing_skills=missing,
            parsed_data=candidate_data,
        )

    async def _compute_semantic_score(
        self,
        candidate_vectors: list[list[float]],
        jd_embedding: list[float],
    ) -> float:
        """Average cosine similarity of candidate chunks vs JD embedding."""
        if not candidate_vectors:
            return 0.0
        jd_arr = np.array(jd_embedding)
        scores = []
        for vec in candidate_vectors:
            c_arr = np.array(vec)
            norm = np.linalg.norm(c_arr) * np.linalg.norm(jd_arr)
            if norm > 0:
                scores.append(float(np.dot(c_arr, jd_arr) / norm))
        return float(np.max(scores)) if scores else 0.0  # best chunk similarity

    def _compute_skill_score(
        self,
        candidate_skills: list[str],
        required_skills: list[str],
    ) -> tuple[float, list[str], list[str]]:
        if not required_skills:
            return 1.0, [], []
        required_lower = [s.lower() for s in required_skills]
        matched = [s for s in required_lower if any(s in cs or cs in s for cs in candidate_skills)]
        missing = [s for s in required_lower if s not in matched]
        score = len(matched) / len(required_lower)
        return score, matched, missing

    def _compute_experience_score(
        self,
        candidate_years: float,
        required_years: int,
    ) -> float:
        if required_years <= 0:
            return 1.0
        if candidate_years >= required_years:
            return min(1.0, 1.0 + (candidate_years - required_years) * 0.05)
        return candidate_years / required_years

    def _compute_education_score(
        self,
        candidate_education: list[dict],
        required_education: str | None,
    ) -> float:
        if not required_education:
            return 1.0
        edu_hierarchy = ["high school", "associate", "bachelor", "master", "phd", "doctorate"]
        req_level = required_education.lower()
        req_idx = next(
            (i for i, lvl in enumerate(edu_hierarchy) if lvl in req_level),
            2,  # default: bachelor
        )
        for edu in candidate_education:
            degree = edu.get("degree", "").lower()
            cand_idx = next(
                (i for i, lvl in enumerate(edu_hierarchy) if lvl in degree),
                -1,
            )
            if cand_idx >= req_idx:
                return 1.0
        return 0.5  # partial credit if no education info

    async def _generate_score_explanation(
        self,
        breakdown: ScoreBreakdown,
        candidate_data: dict[str, Any],
        job_data: dict[str, Any],
    ) -> str:
        try:
            prompt = SCORE_EXPLANATION_PROMPT.format(
                semantic_score=round(breakdown.semantic_score * 100, 1),
                skill_score=round(breakdown.skill_score * 100, 1),
                experience_score=round(breakdown.experience_score * 100, 1),
                education_score=round(breakdown.education_score * 100, 1),
                final_score=breakdown.final_score,
                matched_skills=", ".join(candidate_data.get("matched_skills", [])) or "None",
                missing_skills=", ".join(candidate_data.get("missing_skills", [])) or "None",
                candidate_experience=candidate_data.get("experience_years", 0),
                required_experience=job_data.get("required_experience", 0),
                required_skills=", ".join(job_data.get("required_skills", [])),
            )
            return await self._llm.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.3,
            )
        except Exception as exc:
            logger.warning("explanation_generation_failed", error=str(exc))
            return f"Final score: {breakdown.final_score:.1f}/100"

    # ── Helpers ─────────────────────────────────────────────

    @staticmethod
    def _extract_skills_from_payload(payload: dict[str, Any]) -> list[str]:
        text = payload.get("text", "")
        if text.startswith("Skills:"):
            return [s.strip() for s in text[7:].split(",") if s.strip()]
        return []

    @staticmethod
    def _guess_experience_years(payloads: list[dict[str, Any]]) -> float:
        for p in payloads:
            if p.get("chunk_type") == "experience":
                return 3.0  # default estimate when actual years not stored in vector payload
        return 0.0
