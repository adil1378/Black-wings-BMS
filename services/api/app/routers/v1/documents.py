"""Workspace-scoped business document routes."""

import asyncio
import re
from urllib import error as url_error
from urllib import request as url_request
from uuid import UUID, uuid4

import asyncpg
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from pydantic import BaseModel

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.config import get_settings
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.dependencies.context import build_workspace_request_context
from app.routers.v1.context import get_workspace_id_header
from app.services.document_chunking import (
    chunk_document_text,
    replace_document_chunks,
    soft_delete_document_chunks,
)
from app.services.document_text_extraction import extract_document_text
from app.services.permissions import require_permission

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

DOCUMENT_BUCKET = "business-documents"
DOCUMENTS_MIGRATION_ERROR = "Business documents database migration is not applied."
DOCUMENT_STORAGE_NOT_CONFIGURED_ERROR = (
    "Document storage is not configured. Missing SUPABASE_URL or "
    "SUPABASE_SERVICE_ROLE_KEY."
)
DOCUMENT_STORAGE_BUCKET_MISSING_ERROR = (
    "Document storage bucket business-documents is missing."
)
DOCUMENT_STORAGE_UNAUTHORIZED_ERROR = (
    "Document storage service role key is invalid or unauthorized."
)
MAX_DOCUMENT_SIZE_BYTES = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".csv",
    ".xlsx",
    ".doc",
    ".docx",
    ".png",
    ".jpg",
    ".jpeg",
}
ALLOWED_CATEGORIES = {
    "Business Documents",
    "Product Lists",
    "Customer Files",
    "Invoices and Bills",
    "Policies and SOPs",
    "FAQs and Support Knowledge",
    "Sales and Marketing Material",
    "Other",
}


class DocumentWorkspaceSummary(BaseModel):
    id: UUID


class BusinessDocumentSummary(BaseModel):
    id: UUID
    title: str | None
    category: str
    file_name: str
    content_type: str | None
    size_bytes: int | None
    status: str
    created_at: str


class BusinessDocumentListResponse(BaseModel):
    workspace: DocumentWorkspaceSummary
    documents: list[BusinessDocumentSummary]
    setup_complete: bool


class DocumentSetupCompleteResponse(BaseModel):
    workspace: DocumentWorkspaceSummary
    setup_complete: bool


def _safe_file_name(file_name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", file_name.strip())
    return cleaned.strip(".-") or "document"


def _file_extension(file_name: str) -> str:
    lowered = file_name.lower()
    for extension in ALLOWED_EXTENSIONS:
        if lowered.endswith(extension):
            return extension
    return ""


def _document_from_row(row) -> BusinessDocumentSummary:
    return BusinessDocumentSummary(
        id=row["id"],
        title=row["title"],
        category=row["category"],
        file_name=row["file_name"],
        content_type=row["content_type"],
        size_bytes=row["size_bytes"],
        status=row["status"],
        created_at=row["created_at"].isoformat(),
    )


async def _require_document_permission(context, connection: asyncpg.Connection, action: str) -> None:
    await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="documents",
        action=action,
    )


def _raise_documents_migration_error() -> None:
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=DOCUMENTS_MIGRATION_ERROR,
    )


def _is_missing_documents_migration(exc: Exception) -> bool:
    return isinstance(
        exc,
        (asyncpg.UndefinedTableError, asyncpg.UndefinedColumnError),
    )


async def process_document_text(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    document_id: UUID,
    content: bytes,
    file_extension: str,
) -> None:
    """Extract and store document text chunks when supported."""

    extraction = extract_document_text(
        content=content,
        file_extension=file_extension,
    )
    if extraction.error is not None:
        await connection.fetchrow(
            """
            update business_documents
            set
              processing_error = $3,
              text_extracted_at = null
            where id = $1
              and workspace_id = $2
              and deleted_at is null
            returning id
            """,
            document_id,
            workspace_id,
            extraction.error,
        )
        return

    chunks = chunk_document_text(extraction.text or "")
    if not chunks:
        await connection.fetchrow(
            """
            update business_documents
            set
              processing_error = 'Text extraction produced no readable content.',
              text_extracted_at = null
            where id = $1
              and workspace_id = $2
              and deleted_at is null
            returning id
            """,
            document_id,
            workspace_id,
        )
        return

    await replace_document_chunks(
        connection=connection,
        workspace_id=workspace_id,
        document_id=document_id,
        chunks=chunks,
    )
    await connection.fetchrow(
        """
        update business_documents
        set
          text_extracted_at = now(),
          processing_error = null
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id
        """,
        document_id,
        workspace_id,
    )


def get_document_storage_config() -> tuple[str, str]:
    """Return validated Supabase Storage settings without exposing secrets."""

    settings = get_settings()
    service_key = (
        settings.supabase_service_role_key.get_secret_value()
        if settings.supabase_service_role_key is not None
        else ""
    )
    if not settings.supabase_url.strip() or not service_key.strip():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DOCUMENT_STORAGE_NOT_CONFIGURED_ERROR,
        )
    return settings.supabase_url.rstrip("/"), service_key


def map_storage_http_error(exc: url_error.HTTPError) -> HTTPException:
    """Map Supabase Storage failures to safe user-facing errors."""

    if exc.code == 404:
        return HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DOCUMENT_STORAGE_BUCKET_MISSING_ERROR,
        )
    if exc.code in {401, 403}:
        return HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DOCUMENT_STORAGE_UNAUTHORIZED_ERROR,
        )
    return HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Document upload failed.",
    )


async def upload_document_bytes(
    *,
    storage_path: str,
    content: bytes,
    content_type: str | None,
) -> None:
    """Upload document bytes to Supabase Storage through backend-only credentials."""

    base_url, service_key = get_document_storage_config()
    object_url = (
        f"{base_url}/storage/v1/object/{DOCUMENT_BUCKET}/{storage_path}"
    )

    def _upload() -> None:
        request = url_request.Request(
            object_url,
            data=content,
            method="POST",
            headers={
                "Authorization": f"Bearer {service_key}",
                "apikey": service_key,
                "Content-Type": content_type or "application/octet-stream",
                "x-upsert": "false",
            },
        )
        try:
            with url_request.urlopen(request, timeout=30):
                return
        except url_error.HTTPError as exc:
            raise map_storage_http_error(exc) from exc
        except url_error.URLError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Document upload failed.",
            ) from exc

    await asyncio.to_thread(_upload)


async def delete_document_bytes(storage_path: str) -> None:
    """Best-effort storage deletion. Metadata soft-delete remains authoritative."""

    try:
        base_url, service_key = get_document_storage_config()
    except HTTPException:
        return
    object_url = (
        f"{base_url}/storage/v1/object/{DOCUMENT_BUCKET}/{storage_path}"
    )

    def _delete() -> None:
        request = url_request.Request(
            object_url,
            method="DELETE",
            headers={
                "Authorization": f"Bearer {service_key}",
                "apikey": service_key,
            },
        )
        try:
            with url_request.urlopen(request, timeout=20):
                return
        except (url_error.HTTPError, url_error.URLError):
            return

    await asyncio.to_thread(_delete)


@router.get("", response_model=BusinessDocumentListResponse)
async def list_business_documents(
    category: str | None = Query(default=None),
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> BusinessDocumentListResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_document_permission(context, connection, "view")

    if category is not None and category not in ALLOWED_CATEGORIES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Document category is not supported.",
        )

    resolved_workspace_id = context.workspace_membership.workspace_id
    try:
        documents = await connection.fetch(
            """
            select id, title, category, file_name, content_type, size_bytes, status, created_at
            from business_documents
            where workspace_id = $1
              and deleted_at is null
              and ($2::text is null or category = $2)
            order by created_at desc, id desc
            """,
            resolved_workspace_id,
            category,
        )
        workspace_row = await connection.fetchrow(
            """
            select documents_setup_completed_at
            from business_workspaces
            where id = $1
              and deleted_at is null
            limit 1
            """,
            resolved_workspace_id,
        )
    except Exception as exc:
        if _is_missing_documents_migration(exc):
            _raise_documents_migration_error()
        raise

    return BusinessDocumentListResponse(
        workspace=DocumentWorkspaceSummary(id=resolved_workspace_id),
        documents=[_document_from_row(row) for row in documents],
        setup_complete=bool(
            workspace_row and workspace_row["documents_setup_completed_at"],
        ),
    )


@router.post("/upload", response_model=BusinessDocumentSummary)
async def upload_business_document(
    file: UploadFile = File(...),
    category: str = Form(...),
    title: str | None = Form(default=None),
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> BusinessDocumentSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_document_permission(context, connection, "manage")

    if category not in ALLOWED_CATEGORIES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Document category is not supported.",
        )

    original_name = file.filename or "document"
    extension = _file_extension(original_name)
    if not extension:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Document file type is not supported.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Document file is empty.",
        )
    if len(content) > MAX_DOCUMENT_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Document file is too large.",
        )

    document_id = uuid4()
    file_name = _safe_file_name(original_name)
    resolved_workspace_id = context.workspace_membership.workspace_id
    storage_path = f"{resolved_workspace_id}/{document_id}/{file_name}"

    await upload_document_bytes(
        storage_path=storage_path,
        content=content,
        content_type=file.content_type,
    )

    try:
        row = await connection.fetchrow(
            """
            insert into business_documents (
              id,
              workspace_id,
              uploaded_by,
              title,
              category,
              file_name,
              storage_path,
              content_type,
              size_bytes,
              status
            )
            values ($1, $2, $3, $4, $5, $6, $7, $8, $9, 'uploaded')
            returning id, title, category, file_name, content_type, size_bytes, status, created_at
            """,
            document_id,
            resolved_workspace_id,
            context.user_profile.id,
            title.strip() if title and title.strip() else None,
            category,
            file_name,
            storage_path,
            file.content_type,
            len(content),
        )
    except Exception as exc:
        if _is_missing_documents_migration(exc):
            _raise_documents_migration_error()
        raise
    try:
        await process_document_text(
            connection=connection,
            workspace_id=resolved_workspace_id,
            document_id=document_id,
            content=content,
            file_extension=extension,
        )
    except Exception as exc:
        if _is_missing_documents_migration(exc):
            _raise_documents_migration_error()
        raise
    return _document_from_row(row)


@router.delete("/{document_id}", response_model=BusinessDocumentSummary)
async def delete_business_document(
    document_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> BusinessDocumentSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_document_permission(context, connection, "manage")

    try:
        row = await connection.fetchrow(
            """
            update business_documents
            set
              status = 'deleted',
              deleted_at = now()
            where id = $1
              and workspace_id = $2
              and deleted_at is null
            returning id, title, category, file_name, content_type, size_bytes, status, created_at, storage_path
            """,
            document_id,
            context.workspace_membership.workspace_id,
        )
    except Exception as exc:
        if _is_missing_documents_migration(exc):
            _raise_documents_migration_error()
        raise
    if row is None:
        raise errors.invalid_workspace()

    try:
        await soft_delete_document_chunks(
            connection=connection,
            workspace_id=context.workspace_membership.workspace_id,
            document_id=document_id,
        )
    except Exception as exc:
        if _is_missing_documents_migration(exc):
            _raise_documents_migration_error()
        raise
    await delete_document_bytes(row["storage_path"])
    return _document_from_row(row)


@router.patch("/setup-complete", response_model=DocumentSetupCompleteResponse)
async def mark_documents_setup_complete(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> DocumentSetupCompleteResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_document_permission(context, connection, "manage")

    resolved_workspace_id = context.workspace_membership.workspace_id
    try:
        await connection.fetchrow(
            """
            update business_workspaces
            set documents_setup_completed_at = coalesce(
              documents_setup_completed_at,
              now()
            )
            where id = $1
              and deleted_at is null
            returning id
            """,
            resolved_workspace_id,
        )
    except Exception as exc:
        if _is_missing_documents_migration(exc):
            _raise_documents_migration_error()
        raise

    return DocumentSetupCompleteResponse(
        workspace=DocumentWorkspaceSummary(id=resolved_workspace_id),
        setup_complete=True,
    )
