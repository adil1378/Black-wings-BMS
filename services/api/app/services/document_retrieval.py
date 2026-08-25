"""Workspace-scoped lexical retrieval for extracted business document chunks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from uuid import UUID

import asyncpg


MAX_QUERY_TERMS = 8
MAX_RETRIEVED_CHUNKS = 5
MAX_CHUNK_CONTENT_CHARS = 1600

_STOP_WORDS = {
    "about",
    "after",
    "also",
    "and",
    "are",
    "can",
    "could",
    "does",
    "for",
    "from",
    "have",
    "how",
    "into",
    "our",
    "please",
    "that",
    "the",
    "their",
    "this",
    "what",
    "when",
    "where",
    "which",
    "with",
    "would",
    "you",
    "your",
}


@dataclass(frozen=True)
class RetrievedDocumentChunk:
    document_id: UUID
    title: str
    file_name: str
    category: str
    chunk_index: int
    content_text: str


def extract_retrieval_terms(message: str) -> list[str]:
    """Return a small deterministic set of meaningful lexical query terms."""

    terms: list[str] = []
    for candidate in re.findall(r"[a-z0-9]+", message.lower()):
        if len(candidate) < 3 or candidate in _STOP_WORDS or candidate in terms:
            continue
        terms.append(candidate)
        if len(terms) >= MAX_QUERY_TERMS:
            break
    return terms


async def retrieve_relevant_document_chunks(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    message: str,
    limit: int = MAX_RETRIEVED_CHUNKS,
) -> list[RetrievedDocumentChunk]:
    """Retrieve a bounded set of active chunks for one verified workspace."""

    terms = extract_retrieval_terms(message)
    if not terms:
        return []

    rows = await connection.fetch(
        """
        with query_terms as (
          select unnest($2::text[]) as term
        ),
        ranked_chunks as (
          select
            d.id as document_id,
            coalesce(nullif(trim(d.title), ''), d.file_name) as title,
            d.file_name,
            d.category,
            c.chunk_index,
            left(c.content_text, $3) as content_text,
            (
              select count(*)
              from query_terms qt
              where lower(c.content_text) like '%' || qt.term || '%'
                 or lower(coalesce(d.title, '')) like '%' || qt.term || '%'
                 or lower(d.file_name) like '%' || qt.term || '%'
                 or lower(d.category) like '%' || qt.term || '%'
            ) as match_count
          from business_document_chunks c
          join business_documents d
            on d.id = c.document_id
           and d.workspace_id = c.workspace_id
          where c.workspace_id = $1
            and d.workspace_id = $1
            and c.deleted_at is null
            and d.deleted_at is null
        )
        select
          document_id,
          title,
          file_name,
          category,
          chunk_index,
          content_text
        from ranked_chunks
        where match_count > 0
        order by match_count desc, document_id, chunk_index
        limit $4
        """,
        workspace_id,
        terms,
        MAX_CHUNK_CONTENT_CHARS,
        max(1, min(limit, MAX_RETRIEVED_CHUNKS)),
    )

    return [
        RetrievedDocumentChunk(
            document_id=row["document_id"],
            title=row["title"],
            file_name=row["file_name"],
            category=row["category"],
            chunk_index=row["chunk_index"],
            content_text=row["content_text"],
        )
        for row in rows
    ]
