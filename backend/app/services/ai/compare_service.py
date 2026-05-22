"""Product comparison with AI-generated summary."""

from sqlalchemy.ext.asyncio import AsyncSession
from app.config import get_settings
from app.repositories.product_repository import ProductRepository
from app.schemas.compare import CompareRequest, CompareResponse, SpecComparisonRow
from app.schemas.product import ProductResponse
from app.services.ai.openai_factory import create_chat_llm


class CompareService:
    def __init__(self) -> None:
        self._repo = ProductRepository()
        self._settings = get_settings()

    def _compare_specs(self, product_a: ProductResponse, product_b: ProductResponse) -> list[SpecComparisonRow]:
        all_keys = sorted(set(product_a.specs.keys()) | set(product_b.specs.keys()))
        rows = []
        for key in all_keys:
            val_a = str(product_a.specs.get(key, "N/A"))
            val_b = str(product_b.specs.get(key, "N/A"))
            winner = None
            if val_a != "N/A" and val_b == "N/A":
                winner = "a"
            elif val_b != "N/A" and val_a == "N/A":
                winner = "b"
            rows.append(SpecComparisonRow(key=key, value_a=val_a, value_b=val_b, winner=winner))
        return rows

    def _generate_summary(
        self, product_a: ProductResponse, product_b: ProductResponse, language: str
    ) -> str:
        if not self._settings.openai_api_key or not self._settings.use_openai_llm:
            cheaper = product_a if product_a.price <= product_b.price else product_b
            pricier = product_b if product_a.price <= product_b.price else product_a
            return (
                f"**{product_a.name}** (₹{product_a.price:,.0f}, {product_a.rating}★) vs "
                f"**{product_b.name}** (₹{product_b.price:,.0f}, {product_b.rating}★).\n\n"
                f"• **Budget pick**: {cheaper.name} saves ₹{abs(product_a.price - product_b.price):,.0f}\n"
                f"• **Premium pick**: {pricier.name} for higher-end features\n"
                f"• Compare specs side-by-side above for detailed differences."
            )

        llm = create_chat_llm(temperature=0.4)
        if llm is None:
            return self._local_summary(product_a, product_b)

        prompt = f"""Compare these two musical instruments for a shopper. Respond in {language}.

Product A: {product_a.name} by {product_a.brand}
Price: ₹{product_a.price}, Rating: {product_a.rating}/5
Description: {product_a.description}
Specs: {product_a.specs}
Tags: {', '.join(product_a.tags)}

Product B: {product_b.name} by {product_b.brand}
Price: ₹{product_b.price}, Rating: {product_b.rating}/5
Description: {product_b.description}
Specs: {product_b.specs}
Tags: {', '.join(product_b.tags)}

Write a concise comparison (3-4 paragraphs) covering sound/quality, value, best use cases, and a recommendation."""

        try:
            response = llm.invoke(prompt)
            return response.content
        except Exception:
            return self._local_summary(product_a, product_b)

    def _local_summary(self, product_a: ProductResponse, product_b: ProductResponse) -> str:
        cheaper = product_a if product_a.price <= product_b.price else product_b
        pricier = product_b if product_a.price <= product_b.price else product_a
        return (
            f"**{product_a.name}** (₹{product_a.price:,.0f}, {product_a.rating}★) vs "
            f"**{product_b.name}** (₹{product_b.price:,.0f}, {product_b.rating}★).\n\n"
            f"The **{cheaper.name}** is the better value option, while the **{pricier.name}** "
            f"offers premium features for serious players. Check the spec table above for a detailed side-by-side."
        )

    async def compare(self, session: AsyncSession, request: CompareRequest) -> CompareResponse:
        products = await self._repo.get_by_ids(session, [request.product_id_a, request.product_id_b])
        product_map = {p.id: p for p in products}

        if request.product_id_a not in product_map or request.product_id_b not in product_map:
            missing = []
            if request.product_id_a not in product_map:
                missing.append(str(request.product_id_a))
            if request.product_id_b not in product_map:
                missing.append(str(request.product_id_b))
            raise ValueError(f"Product(s) not found: {', '.join(missing)}")

        prod_a = ProductResponse.model_validate(product_map[request.product_id_a])
        prod_b = ProductResponse.model_validate(product_map[request.product_id_b])

        return CompareResponse(
            product_a=prod_a,
            product_b=prod_b,
            spec_comparison=self._compare_specs(prod_a, prod_b),
            ai_summary=self._generate_summary(prod_a, prod_b, request.language),
        )
