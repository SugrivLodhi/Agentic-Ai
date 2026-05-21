"""Product API routes."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_product_service
from app.schemas.product import ProductCreate, ProductListResponse, ProductResponse
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=ProductListResponse)
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    category: str | None = Query(None, description="Filter by category slug"),
    search: str | None = Query(None, description="Text search on name/brand/description"),
    session: AsyncSession = Depends(get_db),
    service: ProductService = Depends(get_product_service),
) -> ProductListResponse:
    return await service.list_products(
        session, skip=skip, limit=limit, category_slug=category, search=search
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = await service.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    session: AsyncSession = Depends(get_db),
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    return await service.create_product(session, payload)
