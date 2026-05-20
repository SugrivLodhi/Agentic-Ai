from __future__ import annotations

import enum
from uuid import UUID

from sqlalchemy import Boolean, Enum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class PlanType(str, enum.Enum):
    free = "free"
    starter = "starter"
    professional = "professional"
    enterprise = "enterprise"


class Organization(BaseModel):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    plan_type: Mapped[PlanType] = mapped_column(
        Enum(PlanType, name="plan_type_enum"),
        default=PlanType.free,
        nullable=False,
    )

    max_members: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    max_jobs: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    max_candidates: Mapped[int] = mapped_column(Integer, default=100, nullable=False)

    logo_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    website: Mapped[str | None] = mapped_column(String(512), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    owner_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Relationships
    owner: Mapped["User"] = relationship(  # type: ignore[name-defined]
        "User", foreign_keys=[owner_id], back_populates="owned_organization"
    )
    members: Mapped[list["User"]] = relationship(  # type: ignore[name-defined]
        "User", foreign_keys="User.organization_id", back_populates="organization"
    )
    jobs: Mapped[list["Job"]] = relationship(  # type: ignore[name-defined]
        "Job", back_populates="organization"
    )
    subscription: Mapped["Subscription"] = relationship(  # type: ignore[name-defined]
        "Subscription", back_populates="organization", uselist=False
    )

    __table_args__ = (
        Index("ix_organizations_slug", "slug"),
        Index("ix_organizations_owner_id", "owner_id"),
    )
