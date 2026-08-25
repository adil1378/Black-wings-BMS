"""Workspace-scoped AI Studio asset manager service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from urllib.parse import urlparse
from uuid import UUID

import asyncpg


ASSET_TYPES = {"image", "voice", "video", "document", "campaign", "other"}
ASSET_STATUSES = {"active", "archived", "deleted", "processing", "failed"}
SORT_ORDERS = {
    "newest": "created_at desc, id desc",
    "oldest": "created_at asc, id asc",
    "az": "lower(name) asc, created_at desc",
    "type": "asset_type asc, created_at desc",
    "size": "size_bytes desc nulls last, created_at desc",
}


@dataclass(frozen=True)
class AssetListFilters:
    asset_type: str | None = None
    status: str = "active"
    search: str | None = None
    favorite: bool | None = None
    folder: str | None = None
    tag: str | None = None
    date_filter: str | None = None
    sort: str = "newest"


@dataclass(frozen=True)
class AssetCreateData:
    asset_type: str
    name: str
    prompt: str | None = None
    content_text: str | None = None
    description: str | None = None
    folder: str | None = None
    tags: list[str] | None = None
    status: str = "active"
    engine: str | None = None
    provider: str | None = None
    model: str | None = None
    platform: str | None = None
    aspect_ratio: str | None = None
    duration_seconds: float | None = None
    size_bytes: int | None = None
    mime_type: str | None = None
    media_url: str | None = None
    preview_url: str | None = None
    download_url: str | None = None
    storage_bucket: str | None = None
    storage_path: str | None = None
    generation_time_seconds: float | None = None
    source_generation_id: str | None = None
    source_asset_id: UUID | None = None
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class AssetUpdateData:
    name: str | None = None
    prompt: str | None = None
    content_text: str | None = None
    description: str | None = None
    folder: str | None = None
    tags: list[str] | None = None
    is_favorite: bool | None = None
    platform: str | None = None
    metadata: dict[str, Any] | None = None


def clean_media_url(value: str | None) -> str | None:
    if not value:
        return None
    parsed = urlparse(value.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    return value.strip()


def normalize_asset_type(value: str) -> str:
    candidate = value.strip().lower()
    return candidate if candidate in ASSET_TYPES else "other"


def normalize_status(value: str | None) -> str:
    candidate = (value or "active").strip().lower()
    return candidate if candidate in ASSET_STATUSES else "active"


def normalize_tags(values: list[str] | None) -> list[str]:
    seen: set[str] = set()
    tags: list[str] = []
    for raw in values or []:
        tag = raw.strip()
        key = tag.lower()
        if tag and key not in seen:
            tags.append(tag[:48])
            seen.add(key)
    return tags[:24]


def asset_from_row(row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "workspace_id": row["workspace_id"],
        "created_by": row["created_by"],
        "source_asset_id": row["source_asset_id"],
        "source_generation_id": row["source_generation_id"],
        "asset_type": row["asset_type"],
        "name": row["name"],
        "prompt": row["prompt"],
        "content_text": row["content_text"],
        "description": row["description"],
        "folder": row["folder"],
        "tags": list(row["tags"] or []),
        "is_favorite": row["is_favorite"],
        "status": row["status"],
        "engine": row["engine"],
        "provider": row["provider"],
        "model": row["model"],
        "platform": row["platform"],
        "aspect_ratio": row["aspect_ratio"],
        "duration_seconds": row["duration_seconds"],
        "size_bytes": row["size_bytes"],
        "mime_type": row["mime_type"],
        "media_url": row["media_url"],
        "preview_url": row["preview_url"],
        "download_url": row["download_url"],
        "storage_bucket": row["storage_bucket"],
        "storage_path": row["storage_path"],
        "generation_time_seconds": row["generation_time_seconds"],
        "metadata": dict(row["metadata"] or {}),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "archived_at": row["archived_at"],
        "restored_at": row["restored_at"],
        "deleted_at": row["deleted_at"],
    }


ASSET_SELECT = """
id, workspace_id, created_by, source_asset_id, source_generation_id,
asset_type, name, prompt, content_text, description, folder, tags,
is_favorite, status, engine, provider, model, platform, aspect_ratio,
duration_seconds, size_bytes, mime_type, media_url, preview_url, download_url,
storage_bucket, storage_path, generation_time_seconds, metadata,
created_at, updated_at, archived_at, restored_at, deleted_at
"""


async def list_assets(
    connection: asyncpg.Connection,
    *,
    workspace_id: UUID,
    filters: AssetListFilters,
) -> list[dict[str, Any]]:
    order_by = SORT_ORDERS.get(filters.sort, SORT_ORDERS["newest"])
    rows = await connection.fetch(
        f"""
        select {ASSET_SELECT}
        from ai_assets
        where workspace_id = $1
          and deleted_at is null
          and ($2::text is null or asset_type = $2)
          and ($3::text is null or status = $3)
          and ($4::boolean is null or is_favorite = $4)
          and ($5::text is null or lower(folder) = lower($5))
          and ($6::text is null or $6 = any(tags))
          and (
            $7::text is null
            or name ilike '%' || $7 || '%'
            or coalesce(prompt, '') ilike '%' || $7 || '%'
            or coalesce(content_text, '') ilike '%' || $7 || '%'
            or coalesce(description, '') ilike '%' || $7 || '%'
          )
          and (
            $8::text is null
            or ($8 = 'today' and created_at >= date_trunc('day', now()))
            or ($8 = 'week' and created_at >= now() - interval '7 days')
            or ($8 = 'recent' and created_at >= now() - interval '30 days')
          )
        order by {order_by}
        limit 200
        """,
        workspace_id,
        normalize_asset_type(filters.asset_type) if filters.asset_type else None,
        normalize_status(filters.status) if filters.status else None,
        filters.favorite,
        filters.folder.strip() if filters.folder else None,
        filters.tag.strip() if filters.tag else None,
        filters.search.strip() if filters.search else None,
        filters.date_filter,
    )
    return [asset_from_row(row) for row in rows]


async def create_asset(
    connection: asyncpg.Connection,
    *,
    workspace_id: UUID,
    created_by: UUID | None,
    data: AssetCreateData,
) -> dict[str, Any]:
    row = await connection.fetchrow(
        f"""
        insert into ai_assets (
          workspace_id, created_by, source_asset_id, source_generation_id,
          asset_type, name, prompt, content_text, description, folder, tags,
          status, engine, provider, model, platform, aspect_ratio,
          duration_seconds, size_bytes, mime_type, media_url, preview_url,
          download_url, storage_bucket, storage_path, generation_time_seconds,
          metadata
        )
        values (
          $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14,
          $15, $16, $17, $18, $19, $20, $21, $22, $23, $24, $25, $26, $27
        )
        returning {ASSET_SELECT}
        """,
        workspace_id,
        created_by,
        data.source_asset_id,
        data.source_generation_id,
        normalize_asset_type(data.asset_type),
        data.name.strip()[:180],
        data.prompt,
        data.content_text,
        data.description,
        data.folder,
        normalize_tags(data.tags),
        normalize_status(data.status),
        data.engine,
        data.provider,
        data.model,
        data.platform,
        data.aspect_ratio,
        data.duration_seconds,
        data.size_bytes,
        data.mime_type,
        clean_media_url(data.media_url),
        clean_media_url(data.preview_url),
        clean_media_url(data.download_url),
        data.storage_bucket,
        data.storage_path,
        data.generation_time_seconds,
        data.metadata or {},
    )
    return asset_from_row(row)


async def update_asset(
    connection: asyncpg.Connection,
    *,
    workspace_id: UUID,
    asset_id: UUID,
    data: AssetUpdateData,
    provided_fields: set[str],
) -> dict[str, Any] | None:
    row = await connection.fetchrow(
        f"""
        update ai_assets
        set
          name = case when $3::boolean then $4 else name end,
          prompt = case when $5::boolean then $6 else prompt end,
          content_text = case when $7::boolean then $8 else content_text end,
          description = case when $9::boolean then $10 else description end,
          folder = case when $11::boolean then $12 else folder end,
          tags = case when $13::boolean then $14 else tags end,
          is_favorite = case when $15::boolean then $16 else is_favorite end,
          platform = case when $17::boolean then $18 else platform end,
          metadata = case when $19::boolean then $20 else metadata end
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning {ASSET_SELECT}
        """,
        asset_id,
        workspace_id,
        "name" in provided_fields,
        data.name.strip()[:180] if data.name is not None else None,
        "prompt" in provided_fields,
        data.prompt,
        "content_text" in provided_fields,
        data.content_text,
        "description" in provided_fields,
        data.description,
        "folder" in provided_fields,
        data.folder,
        "tags" in provided_fields,
        normalize_tags(data.tags),
        "is_favorite" in provided_fields,
        data.is_favorite,
        "platform" in provided_fields,
        data.platform,
        "metadata" in provided_fields,
        data.metadata or {},
    )
    return asset_from_row(row) if row else None


async def set_asset_status(
    connection: asyncpg.Connection,
    *,
    workspace_id: UUID,
    asset_id: UUID,
    status: str,
) -> dict[str, Any] | None:
    row = await connection.fetchrow(
        f"""
        update ai_assets
        set
          status = $3,
          archived_at = case when $3 = 'archived' then now() else archived_at end,
          restored_at = case when $3 = 'active' then now() else restored_at end,
          deleted_at = case when $3 = 'deleted' then now() else deleted_at end
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning {ASSET_SELECT}
        """,
        asset_id,
        workspace_id,
        normalize_status(status),
    )
    return asset_from_row(row) if row else None


async def restore_asset(
    connection: asyncpg.Connection,
    *,
    workspace_id: UUID,
    asset_id: UUID,
) -> dict[str, Any] | None:
    row = await connection.fetchrow(
        f"""
        update ai_assets
        set status = 'active', deleted_at = null, archived_at = null, restored_at = now()
        where id = $1
          and workspace_id = $2
        returning {ASSET_SELECT}
        """,
        asset_id,
        workspace_id,
    )
    return asset_from_row(row) if row else None


async def duplicate_asset(
    connection: asyncpg.Connection,
    *,
    workspace_id: UUID,
    asset_id: UUID,
    created_by: UUID | None,
) -> dict[str, Any] | None:
    row = await connection.fetchrow(
        f"""
        insert into ai_assets (
          workspace_id, created_by, source_asset_id, source_generation_id,
          asset_type, name, prompt, content_text, description, folder, tags,
          status, engine, provider, model, platform, aspect_ratio,
          duration_seconds, size_bytes, mime_type, media_url, preview_url,
          download_url, storage_bucket, storage_path, generation_time_seconds,
          metadata
        )
        select
          workspace_id, $3, id, source_generation_id, asset_type,
          left(name || ' copy', 180), prompt, content_text, description,
          folder, tags, 'active', engine, provider, model, platform,
          aspect_ratio, duration_seconds, size_bytes, mime_type, media_url,
          preview_url, download_url, storage_bucket, storage_path,
          generation_time_seconds, metadata
        from ai_assets
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning {ASSET_SELECT}
        """,
        asset_id,
        workspace_id,
        created_by,
    )
    return asset_from_row(row) if row else None

