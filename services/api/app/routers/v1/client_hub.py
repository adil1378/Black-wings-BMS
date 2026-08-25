"""Workspace-scoped Client Hub routes."""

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

router = APIRouter(prefix="/api/v1/client-hub", tags=["client-hub"])

CLIENT_TYPES = "^(customer|lead|partner|vendor|other)$"
CLIENT_STATUSES = "^(active|new|contacted|qualified|inactive|archived)$"
FOLLOW_UP_STATUSES = "^(none|needed|scheduled|completed|blocked)$"


class ClientHubWorkspaceSummary(BaseModel):
    id: UUID


class ClientHubClientSummary(BaseModel):
    id: UUID
    name: str
    type: str
    phone: str | None
    email: str | None
    company: str | None
    status: str
    follow_up_status: str
    notes: str | None


class ClientHubClientListResponse(BaseModel):
    workspace: ClientHubWorkspaceSummary
    clients: list[ClientHubClientSummary]


class ClientHubClientCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    type: str = Field(default="lead", pattern=CLIENT_TYPES)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=254)
    company: str | None = Field(default=None, max_length=200)
    status: str = Field(default="active", pattern=CLIENT_STATUSES)
    follow_up_status: str = Field(default="none", pattern=FOLLOW_UP_STATUSES)
    notes: str | None = Field(default=None, max_length=4000)


class ClientHubClientUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    type: str | None = Field(default=None, pattern=CLIENT_TYPES)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=254)
    company: str | None = Field(default=None, max_length=200)
    status: str | None = Field(default=None, pattern=CLIENT_STATUSES)
    follow_up_status: str | None = Field(default=None, pattern=FOLLOW_UP_STATUSES)
    notes: str | None = Field(default=None, max_length=4000)


def _client_from_row(row) -> ClientHubClientSummary:
    return ClientHubClientSummary(
        id=row["id"],
        name=row["name"],
        type=row["type"],
        phone=row["phone"],
        email=row["email"],
        company=row["company"],
        status=row["status"],
        follow_up_status=row["follow_up_status"],
        notes=row["notes"],
    )


async def _require_client_permission(context, connection: asyncpg.Connection, action: str) -> None:
    await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="customers",
        action=action,
    )


@router.get("/clients", response_model=ClientHubClientListResponse)
async def list_client_hub_clients(
    status_filter: str | None = Query(default=None, alias="status"),
    type_filter: str | None = Query(default=None, alias="type"),
    search: str | None = Query(default=None, max_length=120),
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> ClientHubClientListResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_client_permission(context, connection, "view")

    resolved_workspace_id = context.workspace_membership.workspace_id
    rows = await connection.fetch(
        """
        select id, name, type, phone, email, company, status, follow_up_status, notes
        from client_hub_clients
        where workspace_id = $1
          and deleted_at is null
          and archived_at is null
          and ($2::text is null or status = $2)
          and ($3::text is null or type = $3)
          and (
            $4::text is null
            or name ilike '%' || $4 || '%'
            or coalesce(company, '') ilike '%' || $4 || '%'
            or coalesce(email, '') ilike '%' || $4 || '%'
            or coalesce(phone, '') ilike '%' || $4 || '%'
          )
        order by updated_at desc, name asc, id asc
        """,
        resolved_workspace_id,
        status_filter,
        type_filter,
        search.strip() if search and search.strip() else None,
    )
    return ClientHubClientListResponse(
        workspace=ClientHubWorkspaceSummary(id=resolved_workspace_id),
        clients=[_client_from_row(row) for row in rows],
    )


@router.post("/clients", response_model=ClientHubClientSummary)
async def create_client_hub_client(
    payload: ClientHubClientCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> ClientHubClientSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_client_permission(context, connection, "manage")

    row = await connection.fetchrow(
        """
        insert into client_hub_clients (
          workspace_id,
          created_by,
          name,
          type,
          phone,
          email,
          company,
          status,
          follow_up_status,
          notes
        )
        values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
        returning id, name, type, phone, email, company, status, follow_up_status, notes
        """,
        context.workspace_membership.workspace_id,
        context.user_profile.id,
        payload.name,
        payload.type,
        payload.phone,
        payload.email,
        payload.company,
        payload.status,
        payload.follow_up_status,
        payload.notes,
    )
    return _client_from_row(row)


@router.patch("/clients/{client_id}", response_model=ClientHubClientSummary)
async def update_client_hub_client(
    client_id: UUID,
    payload: ClientHubClientUpdateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> ClientHubClientSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_client_permission(context, connection, "manage")

    provided_fields = payload.model_fields_set
    row = await connection.fetchrow(
        """
        update client_hub_clients
        set
          name = case when $3::boolean then $4 else name end,
          type = case when $5::boolean then $6 else type end,
          phone = case when $7::boolean then $8 else phone end,
          email = case when $9::boolean then $10 else email end,
          company = case when $11::boolean then $12 else company end,
          status = case when $13::boolean then $14 else status end,
          follow_up_status = case when $15::boolean then $16 else follow_up_status end,
          notes = case when $17::boolean then $18 else notes end
        where id = $1
          and workspace_id = $2
          and deleted_at is null
          and archived_at is null
        returning id, name, type, phone, email, company, status, follow_up_status, notes
        """,
        client_id,
        context.workspace_membership.workspace_id,
        "name" in provided_fields,
        payload.name,
        "type" in provided_fields,
        payload.type,
        "phone" in provided_fields,
        payload.phone,
        "email" in provided_fields,
        payload.email,
        "company" in provided_fields,
        payload.company,
        "status" in provided_fields,
        payload.status,
        "follow_up_status" in provided_fields,
        payload.follow_up_status,
        "notes" in provided_fields,
        payload.notes,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _client_from_row(row)


@router.delete("/clients/{client_id}", response_model=ClientHubClientSummary)
async def delete_client_hub_client(
    client_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> ClientHubClientSummary:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_client_permission(context, connection, "manage")

    row = await connection.fetchrow(
        """
        update client_hub_clients
        set
          status = 'archived',
          archived_at = now(),
          deleted_at = now()
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, name, type, phone, email, company, status, follow_up_status, notes
        """,
        client_id,
        context.workspace_membership.workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _client_from_row(row)

