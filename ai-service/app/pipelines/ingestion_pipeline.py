from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

import httpx
import structlog
from qdrant_client.models import PointStruct

from app.core.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.qdrant_service import QdrantService
from app.services.resume_parser import ResumeParser
from app.services.storage_service import StorageService

logger = structlog.get_logger(__name__)


# ── Data models ─────────────────────────────────────────────

@dataclass
class ChunkWithMetadata:
    text: str
    chunk_index: int
    chunk_type: str  # "full", "skills", "experience", "education"
    token_count: int
    char_count: int
    candidate_id: str
    job_id: str
    org_id: str
    resume_id: str


@dataclass
class EmbeddingResult:
    chunk: ChunkWithMetadata
    vector: list[float]
    point_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class ProcessingResult:
    success: bool
    resume_id: str
    candidate_id: str
    point_ids: list[str] = field(default_factory=list)
    raw_text: str = ""
    parsed_data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    steps_completed: list[str] = field(default_factory=list)


class ResumeIngestionPipeline:
    """
    Full resume processing pipeline:
    1. Download from MinIO
    2. Parse text (PDF/DOCX + OCR fallback)
    3. Extract structured candidate profile
    4. Chunk text intelligently
    5. Generate embeddings for each chunk
    6. Store in Qdrant with rich metadata
    7. Update PostgreSQL via main backend API
    """

    def __init__(
        self,
        storage_service: StorageService,
        resume_parser: ResumeParser,
        embedding_service: EmbeddingService,
        qdrant_service: QdrantService,
        http_client: httpx.AsyncClient,
    ) -> None:
        self._storage = storage_service
        self._parser = resume_parser
        self._embeddings = embedding_service
        self._qdrant = qdrant_service
        self._http = http_client

    async def process(self, job_payload: dict[str, Any]) -> ProcessingResult:
        """
        Entry point. job_payload keys:
            resume_id, candidate_id, job_id, org_id, file_path, file_type
        """
        resume_id = job_payload["resume_id"]
        candidate_id = job_payload["candidate_id"]
        job_id = job_payload["job_id"]
        org_id = job_payload["org_id"]
        file_path = job_payload["file_path"]
        file_type = job_payload.get("file_type", "pdf")

        result = ProcessingResult(
            success=False,
            resume_id=resume_id,
            candidate_id=candidate_id,
        )

        log = logger.bind(resume_id=resume_id, candidate_id=candidate_id, org_id=org_id)
        log.info("ingestion_pipeline_started")

        try:
            # 1. Download
            file_bytes = await self._download_resume(file_path)
            result.steps_completed.append("download")
            log.info("step_download_complete", size_bytes=len(file_bytes))

            # 2. Parse text
            raw_text = await self._parse_resume(file_bytes, file_type)
            result.raw_text = raw_text
            result.steps_completed.append("parse")
            log.info("step_parse_complete", text_length=len(raw_text))

            # 3. Extract structured data
            parsed_data = await self._extract_structured_data(raw_text)
            result.parsed_data = parsed_data
            result.steps_completed.append("extract")
            log.info("step_extract_complete", name=parsed_data.get("full_name"))

            # 4. Chunk text
            chunks = self._chunk_text(raw_text, candidate_id, job_id, org_id, resume_id, parsed_data)
            result.steps_completed.append("chunk")
            log.info("step_chunk_complete", chunk_count=len(chunks))

            # 5. Generate embeddings
            embedding_results = await self._generate_embeddings(chunks)
            result.steps_completed.append("embed")
            log.info("step_embed_complete", embedding_count=len(embedding_results))

            # 6. Store in Qdrant
            point_ids = await self._store_in_qdrant(org_id, job_id, embedding_results)
            result.point_ids = point_ids
            result.steps_completed.append("qdrant_store")
            log.info("step_qdrant_store_complete", point_count=len(point_ids))

            # 7. Update PostgreSQL via backend
            await self._update_postgresql(resume_id, candidate_id, raw_text, parsed_data, point_ids)
            result.steps_completed.append("db_update")
            log.info("step_db_update_complete")

            result.success = True
            log.info("ingestion_pipeline_complete")

        except Exception as exc:
            result.error = str(exc)
            log.error("ingestion_pipeline_failed", error=str(exc), exc_info=True)

        return result

    # ── Private steps ───────────────────────────────────────

    async def _download_resume(self, file_path: str) -> bytes:
        return await self._storage.download_file(path=file_path)

    async def _parse_resume(self, file_bytes: bytes, file_type: str) -> str:
        return self._parser.parse_file(file_bytes, file_type)

    async def _extract_structured_data(self, raw_text: str) -> dict[str, Any]:
        return await self._parser.extract_structured_data(raw_text)

    def _chunk_text(
        self,
        raw_text: str,
        candidate_id: str,
        job_id: str,
        org_id: str,
        resume_id: str,
        parsed_data: dict[str, Any],
    ) -> list[ChunkWithMetadata]:
        """
        Create semantically meaningful chunks from resume text.
        Also creates a dedicated skills chunk and an experience summary chunk.
        """
        base_chunks = self._embeddings.chunk_text(raw_text)
        chunks: list[ChunkWithMetadata] = []

        for raw in base_chunks:
            chunks.append(
                ChunkWithMetadata(
                    text=raw["text"],
                    chunk_index=raw["chunk_index"],
                    chunk_type="full",
                    token_count=raw["token_count"],
                    char_count=raw["char_count"],
                    candidate_id=candidate_id,
                    job_id=job_id,
                    org_id=org_id,
                    resume_id=resume_id,
                )
            )

        # Skills dedicated chunk
        skills = parsed_data.get("skills", [])
        if skills:
            skills_text = "Skills: " + ", ".join(skills)
            chunks.append(
                ChunkWithMetadata(
                    text=skills_text,
                    chunk_index=len(chunks),
                    chunk_type="skills",
                    token_count=self._embeddings.count_tokens(skills_text),
                    char_count=len(skills_text),
                    candidate_id=candidate_id,
                    job_id=job_id,
                    org_id=org_id,
                    resume_id=resume_id,
                )
            )

        # Experience summary chunk
        work_exp = parsed_data.get("work_experience", [])
        if work_exp:
            exp_lines = [
                f"{e.get('title', '')} at {e.get('company', '')} ({e.get('duration', '')}): {e.get('description', '')[:200]}"
                for e in work_exp[:5]
            ]
            exp_text = "Work Experience:\n" + "\n".join(exp_lines)
            chunks.append(
                ChunkWithMetadata(
                    text=exp_text,
                    chunk_index=len(chunks),
                    chunk_type="experience",
                    token_count=self._embeddings.count_tokens(exp_text),
                    char_count=len(exp_text),
                    candidate_id=candidate_id,
                    job_id=job_id,
                    org_id=org_id,
                    resume_id=resume_id,
                )
            )

        return chunks

    async def _generate_embeddings(self, chunks: list[ChunkWithMetadata]) -> list[EmbeddingResult]:
        texts = [c.text for c in chunks]
        vectors = await self._embeddings.embed_texts(texts)
        return [
            EmbeddingResult(chunk=chunk, vector=vector)
            for chunk, vector in zip(chunks, vectors)
        ]

    async def _store_in_qdrant(
        self,
        org_id: str,
        job_id: str,
        embedding_results: list[EmbeddingResult],
    ) -> list[str]:
        collection = settings.resume_collection
        await self._qdrant.ensure_collection(collection)

        points: list[PointStruct] = []
        point_ids: list[str] = []

        for er in embedding_results:
            payload = {
                "org_id": org_id,
                "job_id": job_id,
                "candidate_id": er.chunk.candidate_id,
                "resume_id": er.chunk.resume_id,
                "chunk_index": er.chunk.chunk_index,
                "chunk_type": er.chunk.chunk_type,
                "text": er.chunk.text,
                "token_count": er.chunk.token_count,
            }
            points.append(PointStruct(id=er.point_id, vector=er.vector, payload=payload))
            point_ids.append(er.point_id)

        await self._qdrant.upsert_vectors(collection=collection, points=points)
        return point_ids

    async def _update_postgresql(
        self,
        resume_id: str,
        candidate_id: str,
        raw_text: str,
        parsed_data: dict[str, Any],
        point_ids: list[str],
    ) -> None:
        """Notify the main backend to update the candidate record."""
        payload = {
            "resume_id": resume_id,
            "candidate_id": candidate_id,
            "raw_text": raw_text[:50000],  # limit to avoid too-large payloads
            "parsed_data": parsed_data,
            "vector_point_ids": point_ids,
            "processing_status": "completed",
        }
        try:
            resp = await self._http.patch(
                f"/api/v1/internal/resumes/{resume_id}/parsed",
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            logger.info("backend_resume_updated", resume_id=resume_id, status=resp.status_code)
        except Exception as exc:
            logger.error("backend_update_failed", resume_id=resume_id, error=str(exc))
            # Don't re-raise — DB update failure shouldn't fail the whole pipeline
