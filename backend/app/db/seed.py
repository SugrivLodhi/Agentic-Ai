"""
Development seed script.

Usage (from within the backend container or venv):
    python -m app.db.seed

Creates:
  - 1 super-admin user
  - 1 demo organisation with a starter subscription
  - 1 org-admin user
  - 2 recruiter users
  - 3 sample jobs
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.candidate import Candidate, CandidateSource, CandidateStatus
from app.models.job import Job, JobStatus, JobType
from app.models.organization import Organization, PlanType
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from app.models.user import User, UserRole


# ── Seed data ─────────────────────────────────────────────────────────────────

SUPER_ADMIN = {
    "email": "admin@recruitai.dev",
    "full_name": "Super Admin",
    "password": "Admin@123!",
    "role": UserRole.super_admin,
    "is_superuser": True,
    "is_verified": True,
}

DEMO_ORG = {
    "name": "Acme Corp",
    "slug": "acme-corp",
    "description": "A demo organisation for testing RecruitAI",
    "plan_type": PlanType.starter,
    "max_members": 10,
    "max_jobs": 10,
    "max_candidates": 500,
    "is_active": True,
    "is_verified": True,
}

DEMO_USERS = [
    {
        "email": "org.admin@acme.dev",
        "full_name": "Alice Johnson",
        "password": "Demo@123!",
        "role": UserRole.org_admin,
        "is_verified": True,
    },
    {
        "email": "recruiter1@acme.dev",
        "full_name": "Bob Smith",
        "password": "Demo@123!",
        "role": UserRole.recruiter,
        "is_verified": True,
    },
    {
        "email": "recruiter2@acme.dev",
        "full_name": "Carol White",
        "password": "Demo@123!",
        "role": UserRole.recruiter,
        "is_verified": True,
    },
]

DEMO_JOBS = [
    {
        "title": "Senior Backend Engineer (Python/FastAPI)",
        "description": (
            "We're looking for a Senior Backend Engineer to join our platform team. "
            "You'll design and build scalable microservices, APIs, and data pipelines "
            "using Python, FastAPI, PostgreSQL, and Redis."
        ),
        "requirements": (
            "5+ years of Python experience; strong FastAPI / Django REST knowledge; "
            "PostgreSQL optimisation; Redis; Docker/Kubernetes; AWS or GCP."
        ),
        "status": JobStatus.active,
        "job_type": JobType.full_time,
        "location": "Remote – US",
        "department": "Engineering",
        "salary_min": 140_000,
        "salary_max": 180_000,
        "currency": "USD",
        "required_experience_years": 5,
        "required_skills": ["Python", "FastAPI", "PostgreSQL", "Redis", "Docker"],
        "nice_to_have_skills": ["Kubernetes", "AWS", "LangChain"],
        "remote_friendly": True,
    },
    {
        "title": "AI/ML Engineer – LLM Applications",
        "description": (
            "Build and ship AI-powered features using LangChain, OpenAI, and "
            "vector databases. You will own the full ML lifecycle from prototype "
            "to production."
        ),
        "requirements": (
            "3+ years in ML/AI; Python; PyTorch or TensorFlow; LangChain or "
            "LlamaIndex; experience with embeddings and RAG; Qdrant or Pinecone."
        ),
        "status": JobStatus.active,
        "job_type": JobType.full_time,
        "location": "San Francisco, CA / Remote",
        "department": "AI",
        "salary_min": 160_000,
        "salary_max": 220_000,
        "currency": "USD",
        "required_experience_years": 3,
        "required_skills": ["Python", "LangChain", "OpenAI", "Vector DB", "RAG"],
        "nice_to_have_skills": ["Qdrant", "PyTorch", "AWS SageMaker"],
        "remote_friendly": True,
    },
    {
        "title": "Frontend Engineer – React / Next.js",
        "description": (
            "Join our product team to build beautiful, performant user interfaces "
            "for our SaaS recruitment platform. You'll work closely with designers "
            "and backend engineers."
        ),
        "requirements": (
            "4+ years React; Next.js App Router; TypeScript; Tailwind CSS; "
            "TanStack Query; Zustand or Redux; REST / GraphQL APIs."
        ),
        "status": JobStatus.draft,
        "job_type": JobType.full_time,
        "location": "New York, NY",
        "department": "Product",
        "salary_min": 120_000,
        "salary_max": 160_000,
        "currency": "USD",
        "required_experience_years": 4,
        "required_skills": ["React", "Next.js", "TypeScript", "Tailwind CSS"],
        "nice_to_have_skills": ["Figma", "Storybook", "Playwright"],
        "remote_friendly": False,
    },
]

DEMO_CANDIDATES = [
    {
        "first_name": "David",
        "last_name": "Chen",
        "email": "david.chen@example.com",
        "phone": "+1-415-555-0101",
        "status": CandidateStatus.shortlisted,
        "source": CandidateSource.upload,
        "ai_score": 87.5,
        "skills": ["Python", "FastAPI", "PostgreSQL", "Redis", "Docker", "AWS"],
        "experience_years": 6.0,
        "current_title": "Senior Software Engineer",
        "current_company": "TechStartup Inc.",
        "location": "San Francisco, CA",
    },
    {
        "first_name": "Priya",
        "last_name": "Patel",
        "email": "priya.patel@example.com",
        "phone": "+1-650-555-0202",
        "status": CandidateStatus.screening,
        "source": CandidateSource.linkedin,
        "ai_score": 72.0,
        "skills": ["Python", "Django", "PostgreSQL", "Kubernetes"],
        "experience_years": 4.5,
        "current_title": "Backend Engineer",
        "current_company": "CloudBase",
        "location": "Remote",
    },
]


# ── Seed runner ───────────────────────────────────────────────────────────────

async def seed(db: AsyncSession) -> None:
    print("🌱  Seeding development data …")

    # Super admin
    super_admin = User(
        email=SUPER_ADMIN["email"],
        full_name=SUPER_ADMIN["full_name"],
        hashed_password=hash_password(SUPER_ADMIN["password"]),  # type: ignore[arg-type]
        role=SUPER_ADMIN["role"],  # type: ignore[arg-type]
        is_superuser=SUPER_ADMIN["is_superuser"],  # type: ignore[arg-type]
        is_active=True,
        is_verified=SUPER_ADMIN["is_verified"],  # type: ignore[arg-type]
        email_verified_at=datetime.now(timezone.utc),
    )
    db.add(super_admin)
    await db.flush()
    print(f"  ✓ Super admin: {super_admin.email}")

    # Demo organisation
    org = Organization(**DEMO_ORG)
    db.add(org)
    await db.flush()

    # Org users
    org_admin_user: User | None = None
    for u_data in DEMO_USERS:
        user = User(
            email=u_data["email"],
            full_name=u_data["full_name"],
            hashed_password=hash_password(u_data["password"]),  # type: ignore[arg-type]
            role=u_data["role"],  # type: ignore[arg-type]
            organization_id=org.id,
            is_active=True,
            is_verified=u_data["is_verified"],  # type: ignore[arg-type]
            email_verified_at=datetime.now(timezone.utc),
        )
        db.add(user)
        await db.flush()
        print(f"  ✓ User: {user.email}  role={user.role.value}")
        if user.role == UserRole.org_admin:
            org_admin_user = user

    # Set org owner
    if org_admin_user:
        org.owner_id = org_admin_user.id
        db.add(org)

    # Subscription
    sub = Subscription(
        organization_id=org.id,
        plan=SubscriptionPlan.starter,
        status=SubscriptionStatus.active,
    )
    db.add(sub)
    print(f"  ✓ Organisation: {org.name}  plan={sub.plan.value}")

    # Jobs
    for j_data in DEMO_JOBS:
        job = Job(
            organization_id=org.id,
            created_by=org_admin_user.id if org_admin_user else None,
            **j_data,
        )
        db.add(job)
        await db.flush()
        print(f"  ✓ Job: {job.title}  status={job.status.value}")

        # Attach candidates to the first active job only
        if job.status == JobStatus.active and job.title.startswith("Senior Backend"):
            for c_data in DEMO_CANDIDATES:
                candidate = Candidate(
                    organization_id=org.id,
                    job_id=job.id,
                    **c_data,
                )
                db.add(candidate)
                await db.flush()
                print(
                    f"    ✓ Candidate: {candidate.first_name} {candidate.last_name}"
                    f"  score={candidate.ai_score}"
                )

    await db.commit()
    print("\n✅  Seed complete.")
    print("\nDemo credentials:")
    print(f"  Super admin : {SUPER_ADMIN['email']} / {SUPER_ADMIN['password']}")
    print(f"  Org admin   : {DEMO_USERS[0]['email']} / {DEMO_USERS[0]['password']}")
    print(f"  Recruiter   : {DEMO_USERS[1]['email']} / {DEMO_USERS[1]['password']}")


async def main() -> None:
    async with AsyncSessionLocal() as db:
        try:
            await seed(db)
        except Exception as exc:
            await db.rollback()
            print(f"\n❌  Seed failed: {exc}", file=sys.stderr)
            raise


if __name__ == "__main__":
    asyncio.run(main())
