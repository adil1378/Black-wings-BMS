"""Workspace-scoped CRM foundation routes."""

from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.dependencies.context import build_workspace_request_context
from app.routers.v1.context import get_workspace_id_header

router = APIRouter(prefix="/api/v1/crm", tags=["crm"])


class CrmWorkspaceSummary(BaseModel):
    id: UUID


class CrmFoundationSection(BaseModel):
    status: str
    items: list[dict[str, str]]


class CrmFoundationResponse(BaseModel):
    workspace: CrmWorkspaceSummary
    module: str
    status: str
    contacts: CrmFoundationSection
    leads: CrmFoundationSection
    activity: CrmFoundationSection


def _empty_section() -> CrmFoundationSection:
    return CrmFoundationSection(status="empty", items=[])


@router.get("/foundation", response_model=CrmFoundationResponse)
async def get_crm_foundation(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> CrmFoundationResponse:
    """Return a safe empty CRM contract for the verified workspace."""

    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()

    return CrmFoundationResponse(
        workspace=CrmWorkspaceSummary(id=context.workspace_membership.workspace_id),
        module="crm",
        status="foundation",
        contacts=_empty_section(),
        leads=_empty_section(),
        activity=_empty_section(),
    )
