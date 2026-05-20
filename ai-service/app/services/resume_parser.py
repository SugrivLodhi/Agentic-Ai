from __future__ import annotations

import io
import json
import re
from typing import Any

import fitz  # PyMuPDF
import pytesseract
import structlog
from docx import Document
from openai import AsyncOpenAI
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

logger = structlog.get_logger(__name__)

EXTRACTION_SCHEMA = {
    "name": "extract_candidate_profile",
    "description": "Extract structured candidate profile data from resume text.",
    "parameters": {
        "type": "object",
        "properties": {
            "full_name": {"type": "string", "description": "Full name of the candidate"},
            "email": {"type": "string", "description": "Email address"},
            "phone": {"type": "string", "description": "Phone number"},
            "location": {"type": "string", "description": "City, State, Country"},
            "current_title": {"type": "string", "description": "Current or most recent job title"},
            "current_company": {"type": "string", "description": "Current or most recent employer"},
            "experience_years": {"type": "number", "description": "Total years of professional experience"},
            "skills": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Technical and soft skills",
            },
            "education": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "degree": {"type": "string"},
                        "field": {"type": "string"},
                        "institution": {"type": "string"},
                        "year": {"type": "integer"},
                    },
                    "required": ["degree", "institution"],
                },
            },
            "work_experience": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "company": {"type": "string"},
                        "duration": {"type": "string"},
                        "description": {"type": "string"},
                    },
                    "required": ["title", "company"],
                },
            },
            "certifications": {"type": "array", "items": {"type": "string"}},
            "languages": {"type": "array", "items": {"type": "string"}},
            "summary": {"type": "string", "description": "Professional summary or objective"},
        },
        "required": ["full_name", "email", "skills"],
    },
}


class ResumeParser:
    def __init__(self) -> None:
        self._openai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    # ── Public API ──────────────────────────────────────────

    def parse_pdf(self, file_bytes: bytes) -> str:
        """Extract text from PDF; falls back to OCR for scanned pages."""
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages_text: list[str] = []

        for page_num, page in enumerate(doc):
            text = page.get_text("text").strip()
            if len(text) < 50:
                logger.debug("pdf_page_ocr_fallback", page=page_num)
                text = self._ocr_page(page)
            pages_text.append(text)

        doc.close()
        full_text = "\n\n".join(pages_text)
        return self.clean_text(full_text)

    def parse_docx(self, file_bytes: bytes) -> str:
        """Extract text from DOCX file."""
        doc = Document(io.BytesIO(file_bytes))
        paragraphs: list[str] = []

        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                paragraphs.append(text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)

        return self.clean_text("\n".join(paragraphs))

    def parse_file(self, file_bytes: bytes, file_type: str) -> str:
        """Route to correct parser based on file_type."""
        ft = file_type.lower().strip(".")
        if ft == "pdf":
            return self.parse_pdf(file_bytes)
        elif ft in ("docx", "doc"):
            return self.parse_docx(file_bytes)
        elif ft == "txt":
            return self.clean_text(file_bytes.decode("utf-8", errors="replace"))
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def extract_structured_data(self, raw_text: str) -> dict[str, Any]:
        """Use OpenAI function calling to extract structured candidate profile."""
        truncated = raw_text[:12000]  # keep within context

        response = await self._openai.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert HR data extractor. Extract structured information from the resume text. "
                        "Be precise and complete. If information is missing, omit the field or use null."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Extract structured data from this resume:\n\n{truncated}",
                },
            ],
            functions=[EXTRACTION_SCHEMA],
            function_call={"name": "extract_candidate_profile"},
            temperature=0.1,
        )

        func_call = response.choices[0].message.function_call
        if not func_call:
            raise ValueError("OpenAI did not return a function call response")

        try:
            data = json.loads(func_call.arguments)
        except json.JSONDecodeError as exc:
            logger.error("structured_extraction_json_error", error=str(exc))
            raise

        logger.info("structured_data_extracted", name=data.get("full_name"), skills_count=len(data.get("skills", [])))
        return data

    @staticmethod
    def clean_text(text: str) -> str:
        """Remove noise: excessive whitespace, non-printable chars, repeated symbols."""
        # Remove non-printable except newlines/tabs
        text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u00C0-\u024F\u0400-\u04FF]", " ", text)
        # Collapse 3+ newlines into 2
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Collapse horizontal whitespace
        text = re.sub(r"[ \t]{2,}", " ", text)
        # Strip leading/trailing
        return text.strip()

    # ── Private helpers ─────────────────────────────────────

    @staticmethod
    def _ocr_page(page: fitz.Page) -> str:
        """Run Tesseract OCR on a PDF page rendered as an image."""
        pix = page.get_pixmap(dpi=200)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        return pytesseract.image_to_string(img, lang="eng")
