"""Current user and workspace context routes."""

from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.core.request_context import RequestContext
from app.dependencies.auth import get_auth_context
from app.dependencies.context import (
    build_workspace_request_context,
    get_request_context,
    resolve_user_profile,
    resolve_workspace_list,
)
from app.services.permissions import require_permission

router = APIRouter(prefix="/api/v1", tags=["context"])


class AuthSummary(BaseModel):
    authenticated: bool
    auth_user_id: UUID


class ProfileSummary(BaseModel):
    id: UUID
    status: str


class MeResponse(BaseModel):
    auth: AuthSummary
    profile: ProfileSummary


class WorkspaceSummary(BaseModel):
    id: UUID
    membership_id: UUID
    membership_status: str


class WorkspaceListItem(BaseModel):
    id: UUID
    name: str
    slug: str


class WorkspaceListResponse(BaseModel):
    workspaces: list[WorkspaceListItem]


class WorkspaceSetupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    business_type: str | None = Field(default=None, max_length=80)
    industry: str | None = Field(default=None, max_length=120)
    team_size: str | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=160)


class WorkspaceSetupSummary(BaseModel):
    name: str
    business_type: str | None
    industry: str | None
    team_size: str | None
    location: str | None
    documents_setup_complete: bool = False


class WorkspaceSetupResponse(BaseModel):
    workspace: WorkspaceSetupSummary


class CurrentWorkspaceResponse(BaseModel):
    workspace: WorkspaceSummary
    setup: WorkspaceSetupSummary


def _documents_setup_complete(row) -> bool:
    try:
        return bool(row["documents_setup_completed_at"])
    except KeyError:
        return False


def get_workspace_id_header(
    workspace_id_header: str | None = Header(default=None, alias="X-Workspace-Id"),
) -> UUID | None:
    """Parse requested workspace context before any database dependency runs.

    The header is a requested workspace hint only. Authorization is verified later
    against backend-resolved workspace membership.
    """

    if workspace_id_header is None:
        return None

    try:
        return UUID(workspace_id_header)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Workspace-Id header must be a valid UUID.",
        ) from exc

@router.get("/me", response_model=MeResponse)
async def get_me(context: RequestContext = Depends(get_request_context)) -> MeResponse:
    """Return backend-resolved authenticated profile context."""

    return MeResponse(
        auth=AuthSummary(
            authenticated=True,
            auth_user_id=context.auth.auth_user_id,
        ),
        profile=ProfileSummary(
            id=context.user_profile.id,
            status="active",
        ),
    )


@router.get("/workspaces/current", response_model=CurrentWorkspaceResponse)
async def get_current_workspace(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CurrentWorkspaceResponse:
    """Return backend-verified current workspace context."""

    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()

    setup_row = await connection.fetchrow(
        """
        select
          name,
          business_type,
          industry,
          team_size,
          location,
          documents_setup_completed_at
        from business_workspaces
        where id = $1
          and status = 'active'
          and deleted_at is null
        limit 1
        """,
        context.workspace_membership.workspace_id,
    )
    if setup_row is None:
        raise errors.inactive_membership()

    return CurrentWorkspaceResponse(
        workspace=WorkspaceSummary(
            id=context.workspace_membership.workspace_id,
            membership_id=context.workspace_membership.id,
            membership_status="active",
        ),
        setup=WorkspaceSetupSummary(
            name=setup_row["name"],
            business_type=setup_row["business_type"],
            industry=setup_row["industry"],
            team_size=setup_row["team_size"],
            location=setup_row["location"],
            documents_setup_complete=_documents_setup_complete(setup_row),
        ),
    )


@router.get("/workspaces", response_model=WorkspaceListResponse)
async def get_workspaces(
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> WorkspaceListResponse:
    """Return backend-authorized workspace list for the resolved profile."""

    user_profile = await resolve_user_profile(auth, connection)
    workspaces = await resolve_workspace_list(user_profile, connection)
    return WorkspaceListResponse(
        workspaces=[
            WorkspaceListItem(
                id=workspace.id,
                name=workspace.name,
                slug=workspace.slug,
            )
            for workspace in workspaces
        ],
    )


@router.patch("/workspaces/current/setup", response_model=WorkspaceSetupResponse)
async def update_current_workspace_setup(
    payload: WorkspaceSetupRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> WorkspaceSetupResponse:
    """Update safe setup fields for the backend-verified current workspace."""

    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="settings",
        action="manage",
    )

    row = await connection.fetchrow(
        """
        update business_workspaces
        set
          name = $2,
          business_type = $3,
          industry = $4,
          team_size = $5,
          location = $6
        where id = $1
          and status = 'active'
          and deleted_at is null
        returning
          name,
          business_type,
          industry,
          team_size,
          location,
          documents_setup_completed_at
        """,
        context.workspace_membership.workspace_id,
        payload.name,
        payload.business_type,
        payload.industry,
        payload.team_size,
        payload.location,
    )
    if row is None:
        raise errors.inactive_membership()

    return WorkspaceSetupResponse(
        workspace=WorkspaceSetupSummary(
            name=row["name"],
            business_type=row["business_type"],
            industry=row["industry"],
            team_size=row["team_size"],
            location=row["location"],
            documents_setup_complete=_documents_setup_complete(row),
        ),
    )

