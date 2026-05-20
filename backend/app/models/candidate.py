from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class CandidateStatus(str, enum.Enum):
    new = "new"
    screening = "screening"
    shortlisted = "shortlisted"
    interview = "interview"
    offered = "offered"
    hired = "hired"
    rejected = "rejected"


class CandidateSource(str, enum.Enum):
    upload = "upload"
    referral = "referral"
    linkedin = "linkedin"
    indeed = "indeed"
    manual = "manual"


class Candidate(BaseModel):
    __tablename__ = "candidates"

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)

    organization_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    status: Mapped[CandidateStatus] = mapped_column(
        Enum(CandidateStatus, name="candidate_status_enum"),
        default=CandidateStatus.new,
        nullable=False,
        index=True,
    )
    source: Mapped[CandidateSource] = mapped_column(
        Enum(CandidateSource, name="candidate_source_enum"),
        default=CandidateSource.manual,
        nullable=False,
    )

    ai_score: Mapped[float | None] = mapped_column(Float, nullable=True, index=True)
    ai_score_explanation: Mapped[str | None] = mapped_column(Text, nullable=True)

    skills: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    experience_years: Mapped[float | None] = mapped_column(Float, nullable=True)
    education_level: Mapped[str | None] = mapped_column(String(100), nullable=True)
    current_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    current_company: Mapped[str | None] = mapped_column(String(255), nullable=True)

    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    github_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    portfolio_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    screened_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_activity_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    qdrant_point_ids: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list, nullable=False
    )

    # Relationships
    job: Mapped["Job"] = relationship(  # type: ignore[name-defined]
        "Job", back_populates="candidates"
    )
    resumes: Mapped[list["Resume"]] = relationship(  # type: ignore[name-defined]
        "Resume", back_populates="candidate"
    )

    __table_args__ = (
        Index("ix_candidates_organization_id", "organization_id"),
        Index("ix_candidates_job_id", "job_id"),
        Index("ix_candidates_status", "status"),
        Index("ix_candidates_ai_score", "ai_score"),
    )
