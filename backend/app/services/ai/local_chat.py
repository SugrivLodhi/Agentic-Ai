"""Natural-language answers built from catalog context (no external LLM)."""

from __future__ import annotations

from langchain_core.documents import Document

from app.models.product import Product
from app.services.ai.product_context import format_product_block, is_comparison_query


def build_catalog_answer(
    query: str,
    docs: list[Document],
    *,
    focus_product: Product | None = None,
    related_products: list[Product] | None = None,
) -> str:
    catalog = related_products or []
    if focus_product and focus_product not in catalog:
        catalog = [focus_product, *catalog]

    if not catalog and not docs:
        return (
            "I can help you pick instruments from our catalog — guitars, keyboards, drums, "
            "violins, studio gear, and Indian classical instruments. "
            "Tell me what you're looking for, your budget, or ask about a specific product."
        )

    if focus_product and is_comparison_query(query):
        others = [p for p in catalog if p.id != focus_product.id][:3]
        if others:
            lines = [
                f"Here's how **{focus_product.name}** compares with similar options in our store:\n",
                f"**{focus_product.name}** — ₹{focus_product.price:,.0f}, {focus_product.rating}★",
                f"{focus_product.description[:180]}...\n",
            ]
            for p in others:
                diff = p.price - focus_product.price
                price_note = (
                    f"₹{abs(diff):,.0f} cheaper" if diff < 0 else f"₹{diff:,.0f} more" if diff > 0 else "same price"
                )
                lines.append(
                    f"**{p.name}** — ₹{p.price:,.0f}, {p.rating}★ ({price_note} than {focus_product.name})"
                )
            lines.append("\nAsk me about specs, sound, or which suits beginners vs pros.")
            return "\n".join(lines)

    if focus_product:
        specs_preview = ", ".join(
            f"{k}: {v}" for k, v in list((focus_product.specs or {}).items())[:4]
        )
        return (
            f"About **{focus_product.name}** ({focus_product.brand}):\n\n"
            f"• **Price:** ₹{focus_product.price:,.0f}\n"
            f"• **Rating:** {focus_product.rating}★\n"
            f"• **Category:** {focus_product.category.name if focus_product.category else 'N/A'}\n"
            f"• **Highlights:** {specs_preview}\n\n"
            f"{focus_product.description[:280]}{'...' if len(focus_product.description) > 280 else ''}\n\n"
            "Want alternatives, a comparison, or budget options? Just ask."
        )

    if catalog:
        lines = [f"For \"{query}\", these products from our catalog look relevant:\n"]
        for i, product in enumerate(catalog[:3], 1):
            lines.append(
                f"**{i}. {product.name}** — ₹{product.price:,.0f}, {product.rating}★\n"
                f"{product.description[:160]}...\n"
            )
        lines.append("Tell me your budget or skill level for a sharper recommendation.")
        return "\n".join(lines)

    products: list[tuple[str, str]] = []
    seen: set[int] = set()
    for doc in docs:
        pid = doc.metadata.get("product_id")
        if pid in seen:
            continue
        seen.add(pid)
        name = doc.metadata.get("product_name", "Unknown product")
        text = doc.page_content.replace("\n", " ").strip()
        if len(text) > 220:
            text = text[:220].rsplit(" ", 1)[0] + "..."
        products.append((name, text))

    lines = [f"Based on \"{query}\", here are my top picks:\n"]
    for i, (name, text) in enumerate(products[:3], 1):
        lines.append(f"**{i}. {name}**\n{text}\n")
    return "\n".join(lines)
