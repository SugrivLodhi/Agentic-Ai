"""Shared OpenAI / LangChain client factory with local SSL options."""

from __future__ import annotations

import ssl

import httpx
from langchain_openai import ChatOpenAI

from app.config import Settings, get_settings


def configure_ssl_for_local() -> None:
    """Disable SSL verification for local dev when corporate proxies break cert chains."""
    settings = get_settings()
    if not settings.ssl_verify:
        ssl._create_default_https_context = ssl._create_unverified_context  # noqa: S501


def create_chat_llm(settings: Settings | None = None, *, temperature: float = 0.3) -> ChatOpenAI | None:
    settings = settings or get_settings()
    if not settings.openai_api_key:
        return None

    verify = settings.ssl_verify
    http_client = httpx.Client(verify=verify, timeout=120.0)
    http_async_client = httpx.AsyncClient(verify=verify, timeout=120.0)

    return ChatOpenAI(
        model=settings.openai_model,
        openai_api_key=settings.openai_api_key,
        openai_api_base=settings.openai_base_url,
        temperature=temperature,
        http_client=http_client,
        http_async_client=http_async_client,
        max_retries=2,
    )
