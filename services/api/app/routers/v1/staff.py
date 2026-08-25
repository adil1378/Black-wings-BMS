"""Workspace-scoped Staff routes."""

import json
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.dependencies.context import build_workspace_request_context
from app.routers.v1.context import get_workspace_id_header
from app.services.permissions import (
    full_permissions,
    get_current_workspace_permissions,
    normalize_permissions,
    require_permission,
)

router = APIRouter(prefix="/api/v1/staff", tags=["staff"])

ROLE_PATTERN = "^(owner|manager|staff|cashier)$"
STATUS_PATTERN = "^(active|invited|archived)$"
INVITE_STATUS_PATTERN = "^(pending|accepted|cancelled|expired)$"
INVITE_LINK_PATH = "/staff/accept-invite"


class StaffWorkspaceSummary(BaseModel):
    id: UUID


class StaffMemberSummary(BaseModel):
    id: UUID
    name: str
    email: str | None
    phone: str | None
    role: str
    status: str
    permissions: dict[str, dict[str, bool]]
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None = None


class StaffMemberListResponse(BaseModel):
    workspace: StaffWorkspaceSummary
    members: list[StaffMemberSummary]


class StaffCurrentPermissionsResponse(BaseModel):
    workspace: StaffWorkspaceSummary
    role: str
    status: str
    permissions: dict[str, dict[str, bool]]
    source: str


class StaffInviteSummary(BaseModel):
    id: UUID
    staff_member_id: UUID
    email: str | None
    phone: str | None
    status: str
    expires_at: datetime
    created_at: datetime
    updated_at: datetime
    cancelled_at: datetime | None = None
    last_sent_at: datetime | None = None


class StaffInviteListResponse(BaseModel):
    workspace: StaffWorkspaceSummary
    invites: list[StaffInviteSummary]


class StaffInviteCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    role: str = Field(default="staff", pattern=ROLE_PATTERN)
    permissions: dict[str, dict[str, bool]] = Field(default_factory=dict)
    expires_in_days: int = Field(default=7, ge=1, le=30)


class StaffInviteCreateResponse(StaffInviteSummary):
    invite_token: str
    invite_link: str


class StaffInviteAcceptPreview(BaseModel):
    workspace_id: UUID
    workspace_name: str | None = None
    staff_member_name: str
    role: str
    email: str | None
    phone: str | None
    expires_at: datetime
    status: str


class StaffInviteAcceptRequest(BaseModel):
    token: str = Field(min_length=1)


class StaffInviteAcceptResponse(BaseModel):
    workspace_id: UUID
    staff_member_id: UUID
    role: str
    permissions: dict[str, dict[str, bool]]
    status: str


class StaffMemberCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    role: str = Field(default="staff", pattern=ROLE_PATTERN)
    status: str = Field(default="active", pattern=STATUS_PATTERN)
    permissions: dict[str, dict[str, bool]] = Field(default_factory=dict)


class StaffMemberUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    email: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    role: str | None = Field(default=None, pattern=ROLE_PATTERN)
    status: str | None = Field(default=None, pattern=STATUS_PATTERN)
    permissions: dict[str, dict[str, bool]] | None = None


def _generate_invite_token() -> str:
    return secrets.token_urlsafe(32)


def _hash_invite_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _invite_link(token: str) -> str:
    return f"{INVITE_LINK_PATH}?token={token}"


def _member_from_row(row) -> StaffMemberSummary:
    permissions = (
        full_permissions()
        if row["role"] == "owner"
        else normalize_permissions(row["permissions"])
    )
    return StaffMemberSummary(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        phone=row["phone"],
        role=row["role"],
        status=row["status"],
        permissions=permissions,
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        archived_at=row["archived_at"],
    )


def _invite_from_row(row) -> StaffInviteSummary:
    return StaffInviteSummary(
        id=row["id"],
        staff_member_id=row["staff_member_id"],
        email=row["email"],
        phone=row["phone"],
        status=row["status"],
        expires_at=row["expires_at"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        cancelled_at=row["cancelled_at"],
        last_sent_at=row["last_sent_at"],
    )


def _invite_response_from_row(row, token: str) -> StaffInviteCreateResponse:
    summary = _invite_from_row(row)
    return StaffInviteCreateResponse(
        **summary.model_dump(),
        invite_token=token,
        invite_link=_invite_link(token),
    )


def _raise_invalid_invite() -> None:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invite is invalid or no longer available.",
    )


def _ensure_invite_can_be_accepted(row) -> None:
    now = datetime.now(timezone.utc)
    if row is None:
        _raise_invalid_invite()
    if row["status"] == "accepted":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite has already been accepted.",
        )
    if row["status"] == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite has been cancelled.",
        )
    if row["status"] == "expired" or row["expires_at"] <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite has expired.",
        )
    if row["status"] != "pending":
        _raise_invalid_invite()


async def _fetch_invite_by_token_hash(
    *,
    connection: asyncpg.Connection,
    token_hash: str,
):
    return await connection.fetchrow(
        """
        select
          i.id,
          i.workspace_id,
          i.staff_member_id,
          i.email,
          i.phone,
          i.status,
          i.expires_at,
          i.created_at,
          i.updated_at,
          i.cancelled_at,
          i.last_sent_at,
          m.name as staff_member_name,
          m.role,
          m.permissions
        from business_staff_invites i
        join business_staff_members m
          on m.id = i.staff_member_id
         and m.workspace_id = i.workspace_id
        where i.invite_token_hash = $1
        limit 1
        """,
        token_hash,
    )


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


async def _require_staff_manage(context, connection: asyncpg.Connection):
    return await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="staff_management",
        action="manage",
    )


async def _require_staff_view(context, connection: asyncpg.Connection):
    return await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="staff_management",
        action="view",
    )


def _validated_permissions(value: object | None) -> dict[str, dict[str, bool]]:
    try:
        return normalize_permissions(value)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


async def _fetch_member(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    member_id: UUID,
):
    row = await connection.fetchrow(
        """
        select id, workspace_id, user_profile_id, name, email, phone, role, status,
               permissions, created_at, updated_at, archived_at
        from business_staff_members
        where id = $1
          and workspace_id = $2
        limit 1
        """,
        member_id,
        workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return row


async def _fetch_invite(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    invite_id: UUID,
):
    row = await connection.fetchrow(
        """
        select id, workspace_id, staff_member_id, email, phone, status,
               expires_at, created_at, updated_at, cancelled_at, last_sent_at
        from business_staff_invites
        where id = $1
          and workspace_id = $2
        limit 1
        """,
        invite_id,
        workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return row


async def _ensure_owner_safety(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    current_user_profile_id: UUID,
    existing_row,
    next_role: str,
    next_status: str,
    next_permissions: dict[str, dict[str, bool]],
) -> None:
    is_self = existing_row["user_profile_id"] == current_user_profile_id
    if is_self:
        if next_status == "archived":
            raise errors.forbidden("You cannot archive yourself.")
        if existing_row["role"] == "owner" and (
            next_role != "owner"
            or next_status != "active"
            or next_permissions != full_permissions()
        ):
            raise errors.forbidden("Owner access cannot be removed from yourself.")

    if existing_row["role"] == "owner" and (
        next_role != "owner" or next_status == "archived"
    ):
        owner_count = await connection.fetchval(
            """
            select count(*)
            from business_staff_members
            where workspace_id = $1
              and id <> $2
              and role = 'owner'
              and status = 'active'
              and archived_at is null
            """,
            workspace_id,
            existing_row["id"],
        )
        if int(owner_count or 0) < 1:
            raise errors.forbidden("At least one owner must keep full access.")


@router.post("/invites", response_model=StaffInviteCreateResponse)
async def create_staff_invite(
    payload: StaffInviteCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffInviteCreateResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    email = payload.email.strip().lower() if payload.email else None
    phone = payload.phone.strip() if payload.phone else None
    if not email and not phone:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Email or phone is required for a staff invite.",
        )

    permissions = (
        full_permissions()
        if payload.role == "owner"
        else _validated_permissions(payload.permissions)
    )
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=payload.expires_in_days,
    )
    token = _generate_invite_token()
    token_hash = _hash_invite_token(token)
    staff_row = await connection.fetchrow(
        """
        insert into business_staff_members (
          workspace_id, name, email, phone, role, status, permissions, created_by
        )
        values ($1, $2, $3, $4, $5, 'invited', $6::jsonb, $7)
        returning id, name, email, phone, role, status, permissions,
                  created_at, updated_at, archived_at
        """,
        context.workspace_membership.workspace_id,
        payload.name.strip(),
        email,
        phone,
        payload.role,
        json.dumps(permissions),
        context.user_profile.id,
    )
    invite_row = await connection.fetchrow(
        """
        insert into business_staff_invites (
          workspace_id, staff_member_id, email, phone, invite_token_hash,
          status, expires_at, created_by, last_sent_at
        )
        values ($1, $2, $3, $4, $5, 'pending', $6, $7, now())
        returning id, workspace_id, staff_member_id, email, phone, status,
                  expires_at, created_at, updated_at, cancelled_at, last_sent_at
        """,
        context.workspace_membership.workspace_id,
        staff_row["id"],
        email,
        phone,
        token_hash,
        expires_at,
        context.user_profile.id,
    )
    return _invite_response_from_row(invite_row, token)


@router.get("/invites", response_model=StaffInviteListResponse)
async def list_staff_invites(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffInviteListResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_view(context, connection)
    rows = await connection.fetch(
        """
        select id, staff_member_id, email, phone, status,
               expires_at, created_at, updated_at, cancelled_at, last_sent_at
        from business_staff_invites
        where workspace_id = $1
        order by
          case when status = 'pending' then 0 else 1 end,
          created_at desc
        """,
        context.workspace_membership.workspace_id,
    )
    return StaffInviteListResponse(
        workspace=StaffWorkspaceSummary(id=context.workspace_membership.workspace_id),
        invites=[_invite_from_row(row) for row in rows],
    )


@router.get("/invites/accept", response_model=StaffInviteAcceptPreview)
async def validate_staff_invite(
    token: str = Query(min_length=1),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffInviteAcceptPreview:
    token_hash = _hash_invite_token(token)
    row = await _fetch_invite_by_token_hash(
        connection=connection,
        token_hash=token_hash,
    )
    _ensure_invite_can_be_accepted(row)
    return StaffInviteAcceptPreview(
        workspace_id=row["workspace_id"],
        workspace_name=None,
        staff_member_name=row["staff_member_name"],
        role=row["role"],
        email=row["email"],
        phone=row["phone"],
        expires_at=row["expires_at"],
        status=row["status"],
    )


@router.post("/invites/accept", response_model=StaffInviteAcceptResponse)
async def accept_staff_invite(
    payload: StaffInviteAcceptRequest,
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffInviteAcceptResponse:
    token_hash = _hash_invite_token(payload.token)
    existing = await _fetch_invite_by_token_hash(
        connection=connection,
        token_hash=token_hash,
    )
    _ensure_invite_can_be_accepted(existing)

    profile = await connection.fetchrow(
        """
        select id, auth_user_id
        from user_profiles
        where auth_user_id = $1
        limit 1
        """,
        auth.auth_user_id,
    )
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated profile was not found.",
        )

    accepted = await connection.fetchrow(
        """
        with accepted_invite as (
          update business_staff_invites
          set status = 'accepted',
              accepted_at = now(),
              accepted_by_user_profile_id = $2
          where invite_token_hash = $1
            and status = 'pending'
            and expires_at > now()
          returning id, workspace_id, staff_member_id
        ),
        reactivated_membership as (
          update workspace_memberships
          set status = 'active',
              deleted_at = null,
              updated_at = now()
          from accepted_invite
          where workspace_memberships.workspace_id = accepted_invite.workspace_id
            and workspace_memberships.user_profile_id = $2
          returning workspace_memberships.id,
                    workspace_memberships.workspace_id,
                    workspace_memberships.user_profile_id,
                    workspace_memberships.status
        ),
        inserted_membership as (
          insert into workspace_memberships (
            workspace_id, user_profile_id, status
          )
          select workspace_id, $2, 'active'
          from accepted_invite
          where not exists (select 1 from reactivated_membership)
          returning id, workspace_id, user_profile_id, status
        ),
        active_membership as (
          select id, workspace_id, user_profile_id, status
          from reactivated_membership
          union all
          select id, workspace_id, user_profile_id, status
          from inserted_membership
        ),
        updated_staff as (
          update business_staff_members
          set user_profile_id = $2,
              status = 'active',
              archived_at = null
          where id = (select staff_member_id from accepted_invite)
            and workspace_id = (select workspace_id from accepted_invite)
            and (user_profile_id is null or user_profile_id = $2)
          returning id, workspace_id, role, permissions, status
        )
        select
          updated_staff.id as staff_member_id,
          updated_staff.workspace_id,
          updated_staff.role,
          updated_staff.permissions,
          updated_staff.status
        from updated_staff
        join active_membership
          on active_membership.workspace_id = updated_staff.workspace_id
         and active_membership.user_profile_id = $2
        """,
        token_hash,
        profile["id"],
    )
    if accepted is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite could not be accepted.",
        )

    permissions = (
        full_permissions()
        if accepted["role"] == "owner"
        else normalize_permissions(accepted["permissions"])
    )
    return StaffInviteAcceptResponse(
        workspace_id=accepted["workspace_id"],
        staff_member_id=accepted["staff_member_id"],
        role=accepted["role"],
        permissions=permissions,
        status=accepted["status"],
    )


@router.post("/invites/{invite_id}/cancel", response_model=StaffInviteSummary)
async def cancel_staff_invite(
    invite_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffInviteSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    existing = await _fetch_invite(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        invite_id=invite_id,
    )
    if existing["status"] != "pending":
        raise errors.forbidden("Only pending invites can be cancelled.")
    row = await connection.fetchrow(
        """
        update business_staff_invites
        set status = 'cancelled',
            cancelled_at = coalesce(cancelled_at, now())
        where id = $1
          and workspace_id = $2
        returning id, workspace_id, staff_member_id, email, phone, status,
                  expires_at, created_at, updated_at, cancelled_at, last_sent_at
        """,
        invite_id,
        context.workspace_membership.workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _invite_from_row(row)


@router.post("/invites/{invite_id}/resend", response_model=StaffInviteCreateResponse)
async def resend_staff_invite(
    invite_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffInviteCreateResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    existing = await _fetch_invite(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        invite_id=invite_id,
    )
    if existing["status"] != "pending":
        raise errors.forbidden("Only pending invites can be resent.")
    token = _generate_invite_token()
    token_hash = _hash_invite_token(token)
    row = await connection.fetchrow(
        """
        update business_staff_invites
        set invite_token_hash = $3,
            last_sent_at = now()
        where id = $1
          and workspace_id = $2
        returning id, workspace_id, staff_member_id, email, phone, status,
                  expires_at, created_at, updated_at, cancelled_at, last_sent_at
        """,
        invite_id,
        context.workspace_membership.workspace_id,
        token_hash,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _invite_response_from_row(row, token)


@router.get("/permissions/current", response_model=StaffCurrentPermissionsResponse)
async def get_current_staff_permissions(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffCurrentPermissionsResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    current = await get_current_workspace_permissions(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
    )
    return StaffCurrentPermissionsResponse(
        workspace=StaffWorkspaceSummary(id=context.workspace_membership.workspace_id),
        role=current.role,
        status=current.status,
        permissions=current.permissions,
        source=current.source,
    )


@router.get("/members", response_model=StaffMemberListResponse)
async def list_staff_members(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffMemberListResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_view(context, connection)
    rows = await connection.fetch(
        """
        select id, name, email, phone, role, status, permissions,
               created_at, updated_at, archived_at
        from business_staff_members
        where workspace_id = $1
        order by
          case when status = 'active' then 0 when status = 'invited' then 1 else 2 end,
          case when role = 'owner' then 0 when role = 'manager' then 1 else 2 end,
          name asc,
          created_at desc
        """,
        context.workspace_membership.workspace_id,
    )
    return StaffMemberListResponse(
        workspace=StaffWorkspaceSummary(id=context.workspace_membership.workspace_id),
        members=[_member_from_row(row) for row in rows],
    )


@router.post("/members", response_model=StaffMemberSummary)
async def create_staff_member(
    payload: StaffMemberCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffMemberSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    permissions = (
        full_permissions()
        if payload.role == "owner"
        else _validated_permissions(payload.permissions)
    )
    row = await connection.fetchrow(
        """
        insert into business_staff_members (
          workspace_id, name, email, phone, role, status, permissions, created_by
        )
        values ($1, $2, $3, $4, $5, $6, $7::jsonb, $8)
        returning id, name, email, phone, role, status, permissions,
                  created_at, updated_at, archived_at
        """,
        context.workspace_membership.workspace_id,
        payload.name.strip(),
        payload.email.strip() if payload.email else None,
        payload.phone.strip() if payload.phone else None,
        payload.role,
        payload.status,
        json.dumps(permissions),
        context.user_profile.id,
    )
    return _member_from_row(row)


@router.get("/members/{member_id}", response_model=StaffMemberSummary)
async def get_staff_member(
    member_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffMemberSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_view(context, connection)
    row = await _fetch_member(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        member_id=member_id,
    )
    return _member_from_row(row)


@router.patch("/members/{member_id}", response_model=StaffMemberSummary)
async def update_staff_member(
    member_id: UUID,
    payload: StaffMemberUpdateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffMemberSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    existing = await _fetch_member(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        member_id=member_id,
    )

    next_role = payload.role if "role" in payload.model_fields_set else existing["role"]
    next_status = (
        payload.status if "status" in payload.model_fields_set else existing["status"]
    )
    if next_role == "owner":
        next_permissions = full_permissions()
    elif "permissions" in payload.model_fields_set:
        next_permissions = _validated_permissions(payload.permissions)
    else:
        next_permissions = normalize_permissions(existing["permissions"])

    await _ensure_owner_safety(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        current_user_profile_id=context.user_profile.id,
        existing_row=existing,
        next_role=next_role,
        next_status=next_status,
        next_permissions=next_permissions,
    )

    fields = payload.model_fields_set
    row = await connection.fetchrow(
        """
        update business_staff_members
        set
          name = case when $3::boolean then $4 else name end,
          email = case when $5::boolean then $6 else email end,
          phone = case when $7::boolean then $8 else phone end,
          role = $9,
          status = $10,
          permissions = $11::jsonb,
          archived_at = case
            when $10 = 'archived' and archived_at is null then now()
            when $10 <> 'archived' then null
            else archived_at
          end
        where id = $1
          and workspace_id = $2
        returning id, name, email, phone, role, status, permissions,
                  created_at, updated_at, archived_at
        """,
        member_id,
        context.workspace_membership.workspace_id,
        "name" in fields,
        payload.name.strip() if payload.name else None,
        "email" in fields,
        payload.email.strip() if payload.email else None,
        "phone" in fields,
        payload.phone.strip() if payload.phone else None,
        next_role,
        next_status,
        json.dumps(next_permissions),
    )
    if row is None:
        raise errors.invalid_workspace()
    return _member_from_row(row)


@router.delete("/members/{member_id}", response_model=StaffMemberSummary)
async def archive_staff_member(
    member_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffMemberSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    existing = await _fetch_member(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        member_id=member_id,
    )
    next_permissions = (
        full_permissions()
        if existing["role"] == "owner"
        else normalize_permissions(existing["permissions"])
    )
    await _ensure_owner_safety(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        current_user_profile_id=context.user_profile.id,
        existing_row=existing,
        next_role=existing["role"],
        next_status="archived",
        next_permissions=next_permissions,
    )
    row = await connection.fetchrow(
        """
        update business_staff_members
        set status = 'archived',
            archived_at = coalesce(archived_at, now())
        where id = $1
          and workspace_id = $2
        returning id, name, email, phone, role, status, permissions,
                  created_at, updated_at, archived_at
        """,
        member_id,
        context.workspace_membership.workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _member_from_row(row)


@router.patch("/members/{member_id}/restore", response_model=StaffMemberSummary)
async def restore_staff_member(
    member_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> StaffMemberSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_staff_manage(context, connection)
    row = await connection.fetchrow(
        """
        update business_staff_members
        set status = 'active',
            archived_at = null
        where id = $1
          and workspace_id = $2
        returning id, name, email, phone, role, status, permissions,
                  created_at, updated_at, archived_at
        """,
        member_id,
        context.workspace_membership.workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _member_from_row(row)
