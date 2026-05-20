from __future__ import annotations

import enum
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class QuestionCategory(str, enum.Enum):
    technical = "technical"
    behavioral = "behavioral"
    situational = "situational"
    culture_fit = "culture_fit"


class QuestionDifficulty(str, enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class InterviewQuestion(Base, TimestampMixin):
    __tablename__ = "interview_questions"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )

    candidate_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    organization_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    generated_by: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    category: Mapped[QuestionCategory] = mapped_column(
        Enum(QuestionCategory, name="question_category_enum"),
        nullable=False,
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    sample_answer: Mapped[str | None] = mapped_column(Text, nullable=True)

    difficulty: Mapped[QuestionDifficulty] = mapped_column(
        Enum(QuestionDifficulty, name="question_difficulty_enum"),
        default=QuestionDifficulty.medium,
        nullable=False,
    )

    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    __table_args__ = (
        Index("ix_interview_questions_candidate_id", "candidate_id"),
        Index("ix_interview_questions_job_id", "job_id"),
    )
