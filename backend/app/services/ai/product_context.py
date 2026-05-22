"""Build accurate product context blocks for the AI assistant."""

from __future__ import annotations

import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.repositories.product_repository import ProductRepository

COMPARE_PATTERN = re.compile(
    r"\b(compare|vs|versus|alternative|alternatives|cheaper|better|similar|difference|"
    r"differ|instead|other|another|recommend|which one|between)\b",
    re.I,
)


def is_comparison_query(text: str) -> bool:
    return bool(COMPARE_PATTERN.search(text))


def format_product_block(product: Product, *, label: str | None = None) -> str:
    category = product.category.name if product.category else "Unknown"
    specs = "; ".join(f"{k}: {v}" for k, v in (product.specs or {}).items())
    tags = ", ".join(product.tags or [])
    reviews = product.reviews or []
    review_lines = [
        f"- {r.author} ({r.rating}★): {r.title}. {r.content[:120]}"
        for r in reviews[:2]
    ]
    header = label or product.name
    lines = [
        f"=== {header} ===",
        f"ID: {product.id}",
        f"Name: {product.name}",
        f"Brand: {product.brand}",
        f"Category: {category}",
        f"Price: ₹{product.price:,.0f}",
        f"Rating: {product.rating}/5",
        f"Description: {product.description}",
        f"Specs: {specs}",
        f"Tags: {tags}",
    ]
    if review_lines:
        lines.append("Reviews:\n" + "\n".join(review_lines))
    return "\n".join(lines)


def match_products_in_text(products: list[Product], text: str) -> list[Product]:
    text_lower = text.lower()
    matched: list[Product] = []
    seen: set[int] = set()

    for product in products:
        name_lower = product.name.lower()
        brand_lower = product.brand.lower()

        if name_lower in text_lower or brand_lower in text_lower:
            if product.id not in seen:
                matched.append(product)
                seen.add(product.id)
            continue

        name_tokens = [t for t in re.split(r"[\s\-]+", name_lower) if len(t) > 3]
        hits = sum(1 for token in name_tokens if token in text_lower)
        if hits >= 2 or (hits == 1 and len(name_tokens) == 1):
            if product.id not in seen:
                matched.append(product)
                seen.add(product.id)

    return matched


async def gather_product_context(
    session: AsyncSession,
    *,
    question: str,
    product_id: int | None = None,
    context_product_ids: list[int] | None = None,
    retrieved_product_ids: list[int] | None = None,
) -> tuple[list[Product], str | None]:
    """Collect relevant products and format a single context string."""
    repo = ProductRepository()
    all_products, _ = await repo.get_all(session, limit=100)

    ordered_ids: list[int] = []
    focus_label: str | None = None

    def add_id(pid: int | None) -> None:
        if pid and pid not in ordered_ids:
            ordered_ids.append(pid)

    add_id(product_id)
    for pid in context_product_ids or []:
        add_id(pid)

    retrieved = retrieved_product_ids or []
    if not product_id:
        for pid in retrieved:
            add_id(pid)

    if product_id:
        focus_product = await repo.get_by_id(session, product_id)
    else:
        focus_product = None

    for product in match_products_in_text(all_products, question):
        add_id(product.id)

    if focus_product and not is_comparison_query(question):
        for pid in retrieved[:3]:
            add_id(pid)

    if not focus_product:
        focus_product = next((p for p in all_products if p.id == product_id), None) if product_id else None

    if focus_product and is_comparison_query(question):
        same_category = [
            p.id
            for p in all_products
            if p.category_id == focus_product.category_id and p.id != focus_product.id
        ]
        for pid in same_category[:2]:
            add_id(pid)

    if not focus_product and is_comparison_query(question) and len(ordered_ids) < 3:
        for product in all_products[:4]:
            add_id(product.id)

    products = await repo.get_by_ids(session, ordered_ids) if ordered_ids else []
    focus_label = focus_product.name if focus_product else None
    return products, focus_label
