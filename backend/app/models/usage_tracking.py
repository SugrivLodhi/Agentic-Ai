from __future__ import annotations

import enum
from uuid import UUID

from sqlalchemy import ForeignKey, Index, Integer, Numeric, String, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class FeatureType(str, enum.Enum):
    resume_upload = "resume_upload"
    ai_search = "ai_search"
    ai_chat = "ai_chat"
    candidate_rank = "candidate_rank"


class UsageTracking(Base, TimestampMixin):
    __tablename__ = "usage_tracking"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )

    organization_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    feature: Mapped[FeatureType] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost_usd: Mapped[float | None] = mapped_column(Numeric(10, 6), nullable=True)

    extra_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True, name="metadata")

    __table_args__ = (
        Index("ix_usage_tracking_organization_id", "organization_id"),
        Index("ix_usage_tracking_feature", "feature"),
        Index("ix_usage_tracking_created_at", "created_at"),
    )
