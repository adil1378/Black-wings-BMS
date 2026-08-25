"""Workspace-scoped document chunking helpers."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from uuid import UUID

import asyncpg


MAX_CHUNK_CHARS = 1800
CHUNK_OVERLAP_CHARS = 180


@dataclass(frozen=True)
class DocumentChunk:
    chunk_index: int
    content_text: str
    content_hash: str
    char_count: int
    token_count: int | None


def _approximate_token_count(text: str) -> int:
    return max(1, len(text.split()))


def chunk_document_text(
    text: str,
    *,
    max_chunk_chars: int = MAX_CHUNK_CHARS,
    overlap_chars: int = CHUNK_OVERLAP_CHARS,
) -> list[DocumentChunk]:
    """Split text into deterministic chunks with small overlap."""

    normalized = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    if not normalized:
        return []

    chunks: list[DocumentChunk] = []
    start = 0
    chunk_index = 0
    text_length = len(normalized)

    while start < text_length:
        end = min(start + max_chunk_chars, text_length)
        if end < text_length:
            boundary = max(
                normalized.rfind("\n\n", start, end),
                normalized.rfind("\n", start, end),
                normalized.rfind(". ", start, end),
                normalized.rfind(" ", start, end),
            )
            if boundary > start + max_chunk_chars // 2:
                end = boundary + 1

        content = normalized[start:end].strip()
        if content:
            content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
            chunks.append(
                DocumentChunk(
                    chunk_index=chunk_index,
                    content_text=content,
                    content_hash=content_hash,
                    char_count=len(content),
                    token_count=_approximate_token_count(content),
                ),
            )
            chunk_index += 1

        if end >= text_length:
            break
        start = max(end - overlap_chars, start + 1)

    return chunks


async def replace_document_chunks(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    document_id: UUID,
    chunks: list[DocumentChunk],
) -> None:
    """Replace active chunks for one workspace-scoped document."""

    await connection.fetchrow(
        """
        update business_document_chunks
        set deleted_at = now()
        where workspace_id = $1
          and document_id = $2
          and deleted_at is null
        returning id
        """,
        workspace_id,
        document_id,
    )

    for chunk in chunks:
        await connection.fetchrow(
            """
            insert into business_document_chunks (
              workspace_id,
              document_id,
              chunk_index,
              content_text,
              content_hash,
              char_count,
              token_count
            )
            values ($1, $2, $3, $4, $5, $6, $7)
            returning id
            """,
            workspace_id,
            document_id,
            chunk.chunk_index,
            chunk.content_text,
            chunk.content_hash,
            chunk.char_count,
            chunk.token_count,
        )


async def soft_delete_document_chunks(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    document_id: UUID,
) -> None:
    """Soft-delete chunks for one workspace-scoped document."""

    await connection.fetchrow(
        """
        update business_document_chunks
        set deleted_at = now()
        where workspace_id = $1
          and document_id = $2
          and deleted_at is null
        returning id
        """,
        workspace_id,
        document_id,
    )
