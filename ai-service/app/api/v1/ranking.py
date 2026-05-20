from __future__ import annotations

from dataclasses import asdict
from typing import Annotated, Any

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.deps import get_interview_pipeline, get_ranking_pipeline
from app.pipelines.interview_pipeline import InterviewQuestionPipeline
from app.pipelines.ranking_pipeline import CandidateRankingPipeline

logger = structlog.get_logger(__name__)
router = APIRouter()


# ── Request / Response models ────────────────────────────────

class RankCandidatesRequest(BaseModel):
    job_id: str
    org_id: str
    candidate_ids: list[str] = Field(..., min_length=1, max_length=100)
    job_description: str = Field(..., min_length=10)
    required_skills: list[str] = Field(default_factory=list)
    required_experience: int = Field(default=0, ge=0)
    required_education: str | None = None


class SingleCandidateRankRequest(BaseModel):
    candidate_id: str
    job_id: str
    org_id: str
    job_description: str
    required_skills: list[str] = Field(default_factory=list)
    required_experience: int = Field(default=0, ge=0)
    required_education: str | None = None


class ScoreBreakdownResponse(BaseModel):
    semantic_score: float
    skill_score: float
    experience_score: float
    education_score: float
    final_score: float


class RankedCandidateResponse(BaseModel):
    candidate_id: str
    rank: int
    final_score: float
    breakdown: ScoreBreakdownResponse
    explanation: str
    matched_skills: list[str]
    missing_skills: list[str]


class RankingResponse(BaseModel):
    job_id: str
    org_id: str
    total_candidates: int
    ranked_candidates: list[RankedCandidateResponse]


class GenerateQuestionsRequest(BaseModel):
    candidate_id: str
    job_id: str
    org_id: str
    categories: list[str] = Field(
        default=["technical", "behavioral", "situational"],
        description="Question categories to generate",
    )
    count_per_category: int = Field(default=3, ge=1, le=10)
    job_description: str = Field(default="")


class GeneratedQuestionResponse(BaseModel):
    question: str
    category: str
    difficulty: str
    rationale: str
    sample_answer: str
    follow_up: str


# ── Endpoints ────────────────────────────────────────────────

@router.post(
    "/rank",
    response_model=RankingResponse,
    summary="Rank multiple candidates for a job",
)
async def rank_candidates(
    body: RankCandidatesRequest,
    pipeline: Annotated[CandidateRankingPipeline, Depends(get_ranking_pipeline)],
) -> RankingResponse:
    """
    Score and rank candidates using multi-factor weighted scoring:
    semantic similarity (40%), skill match (30%), experience (20%), education (10%).
    """
    try:
        ranked = await pipeline.rank_candidates(
            job_id=body.job_id,
            org_id=body.org_id,
            candidate_ids=body.candidate_ids,
            job_description=body.job_description,
            required_skills=body.required_skills,
            required_experience=body.required_experience,
            required_education=body.required_education,
        )

        return RankingResponse(
            job_id=body.job_id,
            org_id=body.org_id,
            total_candidates=len(ranked),
            ranked_candidates=[
                RankedCandidateResponse(
                    candidate_id=r.candidate_id,
                    rank=r.rank,
                    final_score=r.final_score,
                    breakdown=ScoreBreakdownResponse(
                        semantic_score=r.breakdown.semantic_score,
                        skill_score=r.breakdown.skill_score,
                        experience_score=r.breakdown.experience_score,
                        education_score=r.breakdown.education_score,
                        final_score=r.breakdown.final_score,
                    ),
                    explanation=r.explanation,
                    matched_skills=r.matched_skills,
                    missing_skills=r.missing_skills,
                )
                for r in ranked
            ],
        )
    except Exception as exc:
        logger.error("ranking_failed", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ranking failed: {exc}",
        )


@router.post(
    "/rank/single",
    response_model=RankedCandidateResponse,
    summary="Score a single candidate",
)
async def rank_single_candidate(
    body: SingleCandidateRankRequest,
    pipeline: Annotated[CandidateRankingPipeline, Depends(get_ranking_pipeline)],
) -> RankedCandidateResponse:
    """Score a single candidate against a job description."""
    try:
        result = await pipeline.score_single_candidate(
            candidate_id=body.candidate_id,
            job_id=body.job_id,
            org_id=body.org_id,
            job_description=body.job_description,
            required_skills=body.required_skills,
            required_experience=body.required_experience,
            required_education=body.required_education,
        )
        return RankedCandidateResponse(
            candidate_id=result.candidate_id,
            rank=result.rank,
            final_score=result.final_score,
            breakdown=ScoreBreakdownResponse(
                semantic_score=result.breakdown.semantic_score,
                skill_score=result.breakdown.skill_score,
                experience_score=result.breakdown.experience_score,
                education_score=result.breakdown.education_score,
                final_score=result.breakdown.final_score,
            ),
            explanation=result.explanation,
            matched_skills=result.matched_skills,
            missing_skills=result.missing_skills,
        )
    except Exception as exc:
        logger.error("single_ranking_failed", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scoring failed: {exc}",
        )


@router.post(
    "/interview/generate",
    response_model=list[GeneratedQuestionResponse],
    summary="Generate tailored interview questions",
)
async def generate_interview_questions(
    body: GenerateQuestionsRequest,
    pipeline: Annotated[InterviewQuestionPipeline, Depends(get_interview_pipeline)],
) -> list[GeneratedQuestionResponse]:
    """
    Generate personalized interview questions by combining candidate resume context
    with job requirements using LLM with few-shot prompting.
    """
    try:
        questions = await pipeline.generate_questions(
            candidate_id=body.candidate_id,
            job_id=body.job_id,
            org_id=body.org_id,
            categories=body.categories,
            count_per_category=body.count_per_category,
            job_description=body.job_description,
        )
        return [
            GeneratedQuestionResponse(
                question=q.question,
                category=q.category,
                difficulty=q.difficulty,
                rationale=q.rationale,
                sample_answer=q.sample_answer,
                follow_up=q.follow_up,
            )
            for q in questions
        ]
    except Exception as exc:
        logger.error("interview_generation_failed", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Question generation failed: {exc}",
        )
