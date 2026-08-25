"""Workspace-scoped AI Asset Manager routes."""

from __future__ import annotations

from datetime import datetime
from typing import Any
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
from app.services.ai_asset_manager import (
    AssetCreateData,
    AssetListFilters,
    AssetUpdateData,
    create_asset,
    duplicate_asset,
    list_assets,
    restore_asset,
    set_asset_status,
    update_asset,
)

router = APIRouter(prefix="/api/v1/ai/assets", tags=["ai-assets"])

ASSET_TYPE_PATTERN = "^(image|voice|video|document|campaign|other)$"
ASSET_STATUS_PATTERN = "^(active|archived|deleted|processing|failed)$"


class AssetWorkspaceSummary(BaseModel):
    id: UUID


class AiAssetSummary(BaseModel):
    id: UUID
    workspace_id: UUID
    created_by: UUID | None
    source_asset_id: UUID | None
    source_generation_id: str | None
    asset_type: str
    name: str
    prompt: str | None
    content_text: str | None
    description: str | None
    folder: str | None
    tags: list[str]
    is_favorite: bool
    status: str
    engine: str | None
    provider: str | None
    model: str | None
    platform: str | None
    aspect_ratio: str | None
    duration_seconds: float | None
    size_bytes: int | None
    mime_type: str | None
    media_url: str | None
    preview_url: str | None
    download_url: str | None
    storage_bucket: str | None
    storage_path: str | None
    generation_time_seconds: float | None
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
    restored_at: datetime | None
    deleted_at: datetime | None


class AiAssetListResponse(BaseModel):
    workspace: AssetWorkspaceSummary
    assets: list[AiAssetSummary]


class AiAssetCreateRequest(BaseModel):
    asset_type: str = Field(pattern=ASSET_TYPE_PATTERN)
    name: str = Field(min_length=1, max_length=180)
    prompt: str | None = Field(default=None, max_length=8000)
    content_text: str | None = Field(default=None, max_length=20000)
    description: str | None = Field(default=None, max_length=2000)
    folder: str | None = Field(default=None, max_length=120)
    tags: list[str] = Field(default_factory=list, max_length=24)
    status: str = Field(default="active", pattern=ASSET_STATUS_PATTERN)
    engine: str | None = Field(default=None, max_length=80)
    provider: str | None = Field(default=None, max_length=120)
    model: str | None = Field(default=None, max_length=120)
    platform: str | None = Field(default=None, max_length=80)
    aspect_ratio: str | None = Field(default=None, max_length=40)
    duration_seconds: float | None = Field(default=None, ge=0)
    size_bytes: int | None = Field(default=None, ge=0)
    mime_type: str | None = Field(default=None, max_length=120)
    media_url: str | None = Field(default=None, max_length=2000)
    preview_url: str | None = Field(default=None, max_length=2000)
    download_url: str | None = Field(default=None, max_length=2000)
    storage_bucket: str | None = Field(default=None, max_length=120)
    storage_path: str | None = Field(default=None, max_length=500)
    generation_time_seconds: float | None = Field(default=None, ge=0)
    source_generation_id: str | None = Field(default=None, max_length=120)
    source_asset_id: UUID | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AiAssetUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=180)
    prompt: str | None = Field(default=None, max_length=8000)
    content_text: str | None = Field(default=None, max_length=20000)
    description: str | None = Field(default=None, max_length=2000)
    folder: str | None = Field(default=None, max_length=120)
    tags: list[str] | None = Field(default=None, max_length=24)
    is_favorite: bool | None = None
    platform: str | None = Field(default=None, max_length=80)
    metadata: dict[str, Any] | None = None


async def _resolve_workspace(
    *,
    workspace_id: UUID | None,
    auth: AuthContext,
    connection: asyncpg.Connection,
):
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    return context


def _asset_summary(asset: dict[str, Any]) -> AiAssetSummary:
    return AiAssetSummary(**asset)


@router.get("", response_model=AiAssetListResponse)
@router.get("/", response_model=AiAssetListResponse)
async def list_ai_assets(
    type_filter: str | None = Query(default=None, alias="type", pattern=ASSET_TYPE_PATTERN),
    status_filter: str = Query(default="active", alias="status", pattern=ASSET_STATUS_PATTERN),
    search: str | None = Query(default=None, max_length=120),
    favorite: bool | None = None,
    folder: str | None = Query(default=None, max_length=120),
    tag: str | None = Query(default=None, max_length=48),
    date_filter: str | None = Query(default=None, pattern="^(today|week|recent)$"),
    sort: str = Query(default="newest", pattern="^(newest|oldest|az|type|size)$"),
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetListResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    resolved_workspace_id = context.workspace_membership.workspace_id
    assets = await list_assets(
        connection,
        workspace_id=resolved_workspace_id,
        filters=AssetListFilters(
            asset_type=type_filter,
            status=status_filter,
            search=search,
            favorite=favorite,
            folder=folder,
            tag=tag,
            date_filter=date_filter,
            sort=sort,
        ),
    )
    return AiAssetListResponse(
        workspace=AssetWorkspaceSummary(id=resolved_workspace_id),
        assets=[_asset_summary(asset) for asset in assets],
    )


@router.post("", response_model=AiAssetSummary)
@router.post("/", response_model=AiAssetSummary)
async def create_ai_asset(
    payload: AiAssetCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    asset = await create_asset(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        created_by=context.user_profile.id,
        data=AssetCreateData(**payload.model_dump()),
    )
    return _asset_summary(asset)


@router.get("/{asset_id}", response_model=AiAssetSummary)
async def get_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    assets = await list_assets(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        filters=AssetListFilters(status="active"),
    )
    for asset in assets:
        if asset["id"] == asset_id:
            return _asset_summary(asset)
    raise errors.invalid_workspace()


@router.patch("/{asset_id}", response_model=AiAssetSummary)
async def update_ai_asset(
    asset_id: UUID,
    payload: AiAssetUpdateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    asset = await update_asset(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        asset_id=asset_id,
        data=AssetUpdateData(**payload.model_dump()),
        provided_fields=set(payload.model_fields_set),
    )
    if asset is None:
        raise errors.invalid_workspace()
    return _asset_summary(asset)


@router.post("/{asset_id}/duplicate", response_model=AiAssetSummary)
async def duplicate_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    asset = await duplicate_asset(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        asset_id=asset_id,
        created_by=context.user_profile.id,
    )
    if asset is None:
        raise errors.invalid_workspace()
    return _asset_summary(asset)


@router.patch("/{asset_id}/archive", response_model=AiAssetSummary)
async def archive_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    asset = await set_asset_status(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        asset_id=asset_id,
        status="archived",
    )
    if asset is None:
        raise errors.invalid_workspace()
    return _asset_summary(asset)


@router.patch("/{asset_id}/restore", response_model=AiAssetSummary)
async def restore_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    asset = await restore_asset(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        asset_id=asset_id,
    )
    if asset is None:
        raise errors.invalid_workspace()
    return _asset_summary(asset)


@router.delete("/{asset_id}", response_model=AiAssetSummary)
async def delete_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    asset = await set_asset_status(
        connection,
        workspace_id=context.workspace_membership.workspace_id,
        asset_id=asset_id,
        status="deleted",
    )
    if asset is None:
        raise errors.invalid_workspace()
    return _asset_summary(asset)


@router.get("/{asset_id}/preview", response_model=AiAssetSummary)
async def preview_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    return await get_ai_asset(
        asset_id=asset_id,
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )


@router.get("/{asset_id}/download", response_model=AiAssetSummary)
async def download_ai_asset(
    asset_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiAssetSummary:
    return await get_ai_asset(
        asset_id=asset_id,
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
