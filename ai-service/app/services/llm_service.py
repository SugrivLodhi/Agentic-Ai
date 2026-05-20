from __future__ import annotations

import json
import ssl
from typing import Any, AsyncGenerator

import httpx
import structlog
import tiktoken
from langchain_openai import ChatOpenAI
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

logger = structlog.get_logger(__name__)

# Windows dev: bypass SSL cert chain issues
_ssl_context = ssl.create_default_context()
_ssl_context.check_hostname = False
_ssl_context.verify_mode = ssl.CERT_NONE
_http_client = httpx.AsyncClient(verify=False)


class LLMService:
    def __init__(self) -> None:
        self._openai = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            http_client=httpx.AsyncClient(verify=False),
        )
        self._chat = ChatOpenAI(
            model=settings.LLM_MODEL,
            openai_api_key=settings.OPENAI_API_KEY,
            temperature=0.3,
            max_tokens=2048,
            http_client=httpx.Client(verify=False),
        )
        self._tokenizer = tiktoken.encoding_for_model("gpt-4o-mini")

    # ── Core completions ────────────────────────────────────

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def chat_completion(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1024,
        temperature: float = 0.3,
    ) -> str:
        response = await self._openai.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        content = response.choices[0].message.content or ""
        logger.debug(
            "chat_completion",
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
        )
        return content

    async def stream_completion(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.3,
    ) -> AsyncGenerator[str, None]:
        """Stream chat completion tokens as they arrive."""
        stream = await self._openai.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            temperature=temperature,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content

    # ── Structured extraction ───────────────────────────────

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def structured_extraction(
        self,
        prompt: str,
        output_schema: dict[str, Any],
        text: str,
    ) -> dict[str, Any]:
        """Use OpenAI function calling to extract structured data."""
        response = await self._openai.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
            functions=[output_schema],
            function_call={"name": output_schema["name"]},
            temperature=0.1,
        )
        func_call = response.choices[0].message.function_call
        if not func_call:
            raise ValueError("No function call in response")
        return json.loads(func_call.arguments)

    # ── Utilities ───────────────────────────────────────────

    def get_token_count(self, text: str) -> int:
        return len(self._tokenizer.encode(text))

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def summarize_text(self, text: str, max_length: int = 200) -> str:
        """Produce a concise summary of the given text."""
        prompt = (
            f"Summarize the following text in no more than {max_length} words. "
            "Be concise and capture the key points.\n\n"
            f"{text[:6000]}"
        )
        return await self.chat_completion(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_length * 2,
            temperature=0.2,
        )
