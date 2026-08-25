"""Trusted request context foundation."""

from dataclasses import dataclass
from uuid import UUID

from app.core.auth_context import AuthContext


@dataclass(frozen=True, slots=True)
class UserProfileContext:
    id: UUID
    auth_user_id: UUID


@dataclass(frozen=True, slots=True)
class WorkspaceMembershipContext:
    id: UUID
    workspace_id: UUID
    user_profile_id: UUID


@dataclass(frozen=True, slots=True)
class WorkspaceListItemContext:
    id: UUID
    name: str
    slug: str


@dataclass(frozen=True, slots=True)
class RequestContext:
    """Server-resolved request context.

    Frontend workspace IDs are only requested context until the backend verifies
    active profile and active workspace membership.
    """

    auth: AuthContext
    user_profile: UserProfileContext
    workspace_membership: WorkspaceMembershipContext | None = None
