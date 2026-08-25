"""Workspace-scoped Product & Inventory routes."""

from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.dependencies.context import build_workspace_request_context
from app.routers.v1.context import get_workspace_id_header
from app.services.permissions import require_permission

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])

PRODUCT_TYPES = "^(product|service|bundle|digital)$"
PRODUCT_STATUSES = "^(draft|active|archived)$"
CATEGORY_STATUSES = "^(active|archived)$"


class CatalogWorkspaceSummary(BaseModel):
    id: UUID


class CatalogFoundationSection(BaseModel):
    status: str
    items: list[dict[str, str]]


class CatalogFoundationResponse(BaseModel):
    workspace: CatalogWorkspaceSummary
    module: str
    status: str
    products: CatalogFoundationSection
    categories: CatalogFoundationSection
    pricing: CatalogFoundationSection
    inventory: CatalogFoundationSection
    data_contract: CatalogFoundationSection


class CatalogProductSummary(BaseModel):
    id: UUID
    name: str
    slug: str
    sku: str | None
    description: str | None = None
    type: str
    status: str
    unit: str
    price: Decimal | None = None
    currency: str | None = None
    stock_quantity: Decimal | None = None
    low_stock_threshold: Decimal | None = None
    category_ids: list[UUID] = []
    category_names: list[str] = []


class CatalogProductCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=200)
    sku: str | None = Field(default=None, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    type: str = Field(default="product", pattern=PRODUCT_TYPES)
    status: str = Field(default="draft", pattern=PRODUCT_STATUSES)
    unit: str = Field(default="unit", min_length=1, max_length=80)
    price: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    stock_quantity: Decimal | None = Field(default=None, ge=0)
    low_stock_threshold: Decimal | None = Field(default=None, ge=0)
    category_ids: list[UUID] = Field(default_factory=list, max_length=20)


class CatalogProductUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=1, max_length=200)
    sku: str | None = Field(default=None, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    type: str | None = Field(default=None, pattern=PRODUCT_TYPES)
    status: str | None = Field(default=None, pattern=PRODUCT_STATUSES)
    unit: str | None = Field(default=None, min_length=1, max_length=80)
    price: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    stock_quantity: Decimal | None = Field(default=None, ge=0)
    low_stock_threshold: Decimal | None = Field(default=None, ge=0)
    category_ids: list[UUID] | None = Field(default=None, max_length=20)


class CatalogProductListResponse(BaseModel):
    workspace: CatalogWorkspaceSummary
    products: list[CatalogProductSummary]


class CatalogCategorySummary(BaseModel):
    id: UUID
    parent_category_id: UUID | None
    name: str
    slug: str
    description: str | None = None
    status: str


class CatalogCategoryCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    parent_category_id: UUID | None = None
    status: str = Field(default="active", pattern=CATEGORY_STATUSES)


class CatalogCategoryUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    parent_category_id: UUID | None = None
    status: str | None = Field(default=None, pattern=CATEGORY_STATUSES)


class CatalogCategoryListResponse(BaseModel):
    workspace: CatalogWorkspaceSummary
    categories: list[CatalogCategorySummary]


def _empty_section() -> CatalogFoundationSection:
    return CatalogFoundationSection(status="empty", items=[])


def _deferred_section() -> CatalogFoundationSection:
    return CatalogFoundationSection(status="deferred", items=[])


def _row_value(row, key: str, default=None):
    try:
        return row[key]
    except (KeyError, TypeError):
        return default


def _price_to_minor(price: Decimal | None) -> int | None:
    if price is None:
        return None
    return int((price * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _minor_to_price(amount_minor) -> Decimal | None:
    if amount_minor is None:
        return None
    return Decimal(amount_minor) / Decimal("100")


def _product_from_row(row) -> CatalogProductSummary:
    category_ids = _row_value(row, "category_ids", []) or []
    category_names = _row_value(row, "category_names", []) or []
    return CatalogProductSummary(
        id=row["id"],
        name=row["name"],
        slug=row["slug"],
        sku=row["sku"],
        description=row["description"],
        type=row["type"],
        status=row["status"],
        unit=_row_value(row, "unit", "unit") or "unit",
        price=_minor_to_price(_row_value(row, "amount_minor")),
        currency=_row_value(row, "currency_code"),
        stock_quantity=_row_value(row, "quantity_on_hand"),
        low_stock_threshold=_row_value(row, "low_stock_threshold"),
        category_ids=list(category_ids),
        category_names=list(category_names),
    )


def _category_from_row(row) -> CatalogCategorySummary:
    return CatalogCategorySummary(
        id=row["id"],
        parent_category_id=row["parent_category_id"],
        name=row["name"],
        slug=row["slug"],
        description=_row_value(row, "description"),
        status=row["status"],
    )


async def _require_catalog_permission(context, connection: asyncpg.Connection, action: str) -> None:
    await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="products_stock",
        action=action,
    )


async def _replace_product_categories(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    product_id: UUID,
    profile_id: UUID,
    category_ids: list[UUID] | None,
) -> None:
    if category_ids is None:
        return
    await connection.fetchrow(
        """
        update catalog_product_categories
        set deleted_at = now(), updated_by_profile_id = $3
        where workspace_id = $1
          and product_id = $2
          and deleted_at is null
        returning id
        """,
        workspace_id,
        product_id,
        profile_id,
    )
    for category_id in category_ids:
        await connection.fetchrow(
            """
            insert into catalog_product_categories (
              workspace_id,
              product_id,
              category_id,
              created_by_profile_id,
              updated_by_profile_id
            )
            select $1, $2, c.id, $4, $4
            from catalog_categories c
            where c.id = $3
              and c.workspace_id = $1
              and c.deleted_at is null
            returning id
            """,
            workspace_id,
            product_id,
            category_id,
            profile_id,
        )


async def _upsert_product_price(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    product_id: UUID,
    profile_id: UUID,
    price: Decimal | None,
    currency: str | None,
    should_update: bool,
) -> None:
    if not should_update:
        return
    amount_minor = _price_to_minor(price)
    if amount_minor is None:
        await connection.fetchrow(
            """
            update catalog_prices
            set deleted_at = now(), updated_by_profile_id = $3
            where workspace_id = $1
              and product_id = $2
              and price_type = 'base'
              and deleted_at is null
            returning id
            """,
            workspace_id,
            product_id,
            profile_id,
        )
        return
    await connection.fetchrow(
        """
        update catalog_prices
        set status = 'inactive', deleted_at = now(), updated_by_profile_id = $3
        where workspace_id = $1
          and product_id = $2
          and price_type = 'base'
          and deleted_at is null
        returning id
        """,
        workspace_id,
        product_id,
        profile_id,
    )
    await connection.fetchrow(
        """
        insert into catalog_prices (
          workspace_id,
          product_id,
          currency_code,
          amount_minor,
          price_type,
          status,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, $3, $4, 'base', 'active', $5, $5)
        returning id
        """,
        workspace_id,
        product_id,
        (currency or "USD").upper(),
        amount_minor,
        profile_id,
    )


async def _upsert_product_inventory(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    product_id: UUID,
    profile_id: UUID,
    stock_quantity: Decimal | None,
    low_stock_threshold: Decimal | None,
    should_update: bool,
) -> None:
    if not should_update:
        return
    await connection.fetchrow(
        """
        update catalog_inventory
        set deleted_at = now(), updated_by_profile_id = $3
        where workspace_id = $1
          and product_id = $2
          and location_name = 'default'
          and deleted_at is null
        returning id
        """,
        workspace_id,
        product_id,
        profile_id,
    )
    await connection.fetchrow(
        """
        insert into catalog_inventory (
          workspace_id,
          product_id,
          location_name,
          quantity_on_hand,
          low_stock_threshold,
          status,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, 'default', $3, $4, 'active', $5, $5)
        returning id
        """,
        workspace_id,
        product_id,
        stock_quantity or Decimal("0"),
        low_stock_threshold or Decimal("0"),
        profile_id,
    )


@router.get("/foundation", response_model=CatalogFoundationResponse)
async def get_catalog_foundation(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogFoundationResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "view")

    return CatalogFoundationResponse(
        workspace=CatalogWorkspaceSummary(
            id=context.workspace_membership.workspace_id,
        ),
        module="catalog",
        status="foundation",
        products=_empty_section(),
        categories=_empty_section(),
        pricing=_empty_section(),
        inventory=_empty_section(),
        data_contract=_deferred_section(),
    )


@router.get("/products", response_model=CatalogProductListResponse)
async def get_catalog_products(
    search: str | None = Query(default=None, max_length=120),
    category_id: UUID | None = Query(default=None),
    status: str | None = Query(default=None, pattern=PRODUCT_STATUSES),
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogProductListResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "view")

    resolved_workspace_id = context.workspace_membership.workspace_id
    rows = await connection.fetch(
        """
        select
          p.id,
          p.name,
          p.slug,
          p.sku,
          p.description,
          p.type,
          p.status,
          p.unit,
          pr.amount_minor,
          pr.currency_code,
          inv.quantity_on_hand,
          inv.low_stock_threshold,
          coalesce(array_remove(array_agg(distinct c.id), null), '{}') as category_ids,
          coalesce(array_remove(array_agg(distinct c.name), null), '{}') as category_names
        from catalog_products p
        left join catalog_prices pr
          on pr.product_id = p.id
         and pr.workspace_id = p.workspace_id
         and pr.price_type = 'base'
         and pr.status = 'active'
         and pr.deleted_at is null
        left join catalog_inventory inv
          on inv.product_id = p.id
         and inv.workspace_id = p.workspace_id
         and inv.location_name = 'default'
         and inv.deleted_at is null
        left join catalog_product_categories pc
          on pc.product_id = p.id
         and pc.workspace_id = p.workspace_id
         and pc.deleted_at is null
        left join catalog_categories c
          on c.id = pc.category_id
         and c.workspace_id = p.workspace_id
         and c.deleted_at is null
        where p.workspace_id = $1
          and p.deleted_at is null
          and ($2::text is null or p.status = $2)
          and (
            $3::text is null
            or p.name ilike '%' || $3 || '%'
            or coalesce(p.sku, '') ilike '%' || $3 || '%'
            or coalesce(p.description, '') ilike '%' || $3 || '%'
          )
          and (
            $4::uuid is null
            or exists (
              select 1
              from catalog_product_categories filter_pc
              where filter_pc.workspace_id = p.workspace_id
                and filter_pc.product_id = p.id
                and filter_pc.category_id = $4
                and filter_pc.deleted_at is null
            )
          )
        group by p.id, pr.amount_minor, pr.currency_code, inv.quantity_on_hand, inv.low_stock_threshold
        order by p.name asc, p.id asc
        """,
        resolved_workspace_id,
        status,
        search.strip() if search and search.strip() else None,
        category_id,
    )

    return CatalogProductListResponse(
        workspace=CatalogWorkspaceSummary(id=resolved_workspace_id),
        products=[_product_from_row(row) for row in rows],
    )


@router.post("/products", response_model=CatalogProductSummary)
async def create_catalog_product(
    payload: CatalogProductCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogProductSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "manage")

    workspace_id_resolved = context.workspace_membership.workspace_id
    row = await connection.fetchrow(
        """
        insert into catalog_products (
          workspace_id,
          name,
          slug,
          sku,
          description,
          type,
          status,
          unit,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $9)
        returning id, name, slug, sku, description, type, status, unit
        """,
        workspace_id_resolved,
        payload.name,
        payload.slug,
        payload.sku,
        payload.description,
        payload.type,
        payload.status,
        payload.unit,
        context.user_profile.id,
    )
    product_id = row["id"]
    await _upsert_product_price(
        connection=connection,
        workspace_id=workspace_id_resolved,
        product_id=product_id,
        profile_id=context.user_profile.id,
        price=payload.price,
        currency=payload.currency,
        should_update=payload.price is not None,
    )
    await _upsert_product_inventory(
        connection=connection,
        workspace_id=workspace_id_resolved,
        product_id=product_id,
        profile_id=context.user_profile.id,
        stock_quantity=payload.stock_quantity,
        low_stock_threshold=payload.low_stock_threshold,
        should_update=(payload.stock_quantity is not None or payload.low_stock_threshold is not None),
    )
    await _replace_product_categories(
        connection=connection,
        workspace_id=workspace_id_resolved,
        product_id=product_id,
        profile_id=context.user_profile.id,
        category_ids=payload.category_ids,
    )
    product = _product_from_row(row)
    product.price = payload.price
    product.currency = payload.currency if payload.price is not None else None
    product.stock_quantity = payload.stock_quantity
    product.low_stock_threshold = payload.low_stock_threshold
    product.category_ids = payload.category_ids
    return product


@router.patch("/products/{product_id}", response_model=CatalogProductSummary)
async def update_catalog_product(
    product_id: UUID,
    payload: CatalogProductUpdateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogProductSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "manage")

    provided_fields = payload.model_fields_set
    workspace_id_resolved = context.workspace_membership.workspace_id
    row = await connection.fetchrow(
        """
        update catalog_products
        set
          name = case when $3::boolean then $4 else name end,
          slug = case when $5::boolean then $6 else slug end,
          sku = case when $7::boolean then $8 else sku end,
          description = case when $9::boolean then $10 else description end,
          type = case when $11::boolean then $12 else type end,
          status = case when $13::boolean then $14 else status end,
          unit = case when $15::boolean then $16 else unit end,
          updated_by_profile_id = $17
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, name, slug, sku, description, type, status, unit
        """,
        product_id,
        workspace_id_resolved,
        "name" in provided_fields,
        payload.name,
        "slug" in provided_fields,
        payload.slug,
        "sku" in provided_fields,
        payload.sku,
        "description" in provided_fields,
        payload.description,
        "type" in provided_fields,
        payload.type,
        "status" in provided_fields,
        payload.status,
        "unit" in provided_fields,
        payload.unit,
        context.user_profile.id,
    )
    if row is None:
        raise errors.invalid_workspace()
    await _upsert_product_price(
        connection=connection,
        workspace_id=workspace_id_resolved,
        product_id=product_id,
        profile_id=context.user_profile.id,
        price=payload.price,
        currency=payload.currency,
        should_update=("price" in provided_fields or "currency" in provided_fields),
    )
    await _upsert_product_inventory(
        connection=connection,
        workspace_id=workspace_id_resolved,
        product_id=product_id,
        profile_id=context.user_profile.id,
        stock_quantity=payload.stock_quantity,
        low_stock_threshold=payload.low_stock_threshold,
        should_update=(
            "stock_quantity" in provided_fields
            or "low_stock_threshold" in provided_fields
        ),
    )
    await _replace_product_categories(
        connection=connection,
        workspace_id=workspace_id_resolved,
        product_id=product_id,
        profile_id=context.user_profile.id,
        category_ids=payload.category_ids,
    )
    product = _product_from_row(row)
    if "price" in provided_fields:
        product.price = payload.price
    if "currency" in provided_fields:
        product.currency = payload.currency
    if "stock_quantity" in provided_fields:
        product.stock_quantity = payload.stock_quantity
    if "low_stock_threshold" in provided_fields:
        product.low_stock_threshold = payload.low_stock_threshold
    if payload.category_ids is not None:
        product.category_ids = payload.category_ids
    return product


@router.delete("/products/{product_id}", response_model=CatalogProductSummary)
async def delete_catalog_product(
    product_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogProductSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "manage")

    row = await connection.fetchrow(
        """
        update catalog_products
        set
          deleted_at = now(),
          updated_by_profile_id = $3
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, name, slug, sku, description, type, status, unit
        """,
        product_id,
        context.workspace_membership.workspace_id,
        context.user_profile.id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _product_from_row(row)


@router.get("/categories", response_model=CatalogCategoryListResponse)
async def get_catalog_categories(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogCategoryListResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "view")

    resolved_workspace_id = context.workspace_membership.workspace_id
    rows = await connection.fetch(
        """
        select id, parent_category_id, name, slug, description, status
        from catalog_categories
        where workspace_id = $1
          and deleted_at is null
        order by name asc, id asc
        """,
        resolved_workspace_id,
    )

    return CatalogCategoryListResponse(
        workspace=CatalogWorkspaceSummary(id=resolved_workspace_id),
        categories=[_category_from_row(row) for row in rows],
    )


@router.post("/categories", response_model=CatalogCategorySummary)
async def create_catalog_category(
    payload: CatalogCategoryCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogCategorySummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "manage")

    row = await connection.fetchrow(
        """
        insert into catalog_categories (
          workspace_id,
          parent_category_id,
          name,
          slug,
          description,
          status,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, $3, $4, $5, $6, $7, $7)
        returning id, parent_category_id, name, slug, description, status
        """,
        context.workspace_membership.workspace_id,
        payload.parent_category_id,
        payload.name,
        payload.slug,
        payload.description,
        payload.status,
        context.user_profile.id,
    )
    return _category_from_row(row)


@router.patch("/categories/{category_id}", response_model=CatalogCategorySummary)
async def update_catalog_category(
    category_id: UUID,
    payload: CatalogCategoryUpdateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogCategorySummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "manage")

    provided_fields = payload.model_fields_set
    row = await connection.fetchrow(
        """
        update catalog_categories
        set
          name = case when $3::boolean then $4 else name end,
          slug = case when $5::boolean then $6 else slug end,
          description = case when $7::boolean then $8 else description end,
          parent_category_id = case when $9::boolean then $10 else parent_category_id end,
          status = case when $11::boolean then $12 else status end,
          updated_by_profile_id = $13
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, parent_category_id, name, slug, description, status
        """,
        category_id,
        context.workspace_membership.workspace_id,
        "name" in provided_fields,
        payload.name,
        "slug" in provided_fields,
        payload.slug,
        "description" in provided_fields,
        payload.description,
        "parent_category_id" in provided_fields,
        payload.parent_category_id,
        "status" in provided_fields,
        payload.status,
        context.user_profile.id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _category_from_row(row)


@router.delete("/categories/{category_id}", response_model=CatalogCategorySummary)
async def delete_catalog_category(
    category_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CatalogCategorySummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_catalog_permission(context, connection, "manage")

    row = await connection.fetchrow(
        """
        update catalog_categories
        set
          status = 'archived',
          deleted_at = now(),
          updated_by_profile_id = $3
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, parent_category_id, name, slug, description, status
        """,
        category_id,
        context.workspace_membership.workspace_id,
        context.user_profile.id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _category_from_row(row)
