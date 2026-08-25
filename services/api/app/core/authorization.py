"""Backend authorization helper foundation."""

from uuid import UUID

from fastapi import HTTPException

from app.core import errors
from app.core.request_context import RequestContext


def require_authenticated_context(context: RequestContext) -> RequestContext:
    """Require a server-resolved authenticated request context."""

    return context


def require_workspace_context(
    context: RequestContext,
    workspace_id: UUID,
) -> RequestContext:
    """Require active membership for the requested workspace.

    This is a foundation helper. Full role/permission checks remain deferred.
    """

    membership = context.workspace_membership
    if membership is None or membership.workspace_id != workspace_id:
        raise errors.forbidden("Workspace access is not allowed.")
    return context


def deny_business_action(detail: str = "Permission denied.") -> HTTPException:
    """Return a safe denial for deferred business authorization paths."""

    return errors.forbidden(detail)
