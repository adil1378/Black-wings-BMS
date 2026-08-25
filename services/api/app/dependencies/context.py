"""Request context dependencies for FastAPI routes."""

from uuid import UUID

import asyncpg
from fastapi import Depends

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.core.request_context import (
    RequestContext,
    UserProfileContext,
    WorkspaceListItemContext,
    WorkspaceMembershipContext,
)
from app.dependencies.auth import get_auth_context


async def resolve_user_profile(
    auth: AuthContext,
    connection: asyncpg.Connection,
) -> UserProfileContext:
    """Resolve or create the app profile for the authenticated Supabase user."""

    row = await connection.fetchrow(
        """
        select id, auth_user_id
        from user_profiles
        where auth_user_id = $1
          and status = 'active'
          and deleted_at is null
        limit 1
        """,
        auth.auth_user_id,
    )
    if row is None:
        row = await connection.fetchrow(
            """
            insert into user_profiles (auth_user_id, status)
            select $1, 'active'
            where not exists (
              select 1
              from user_profiles
              where auth_user_id = $1
                and deleted_at is null
            )
            returning id, auth_user_id
            """,
            auth.auth_user_id,
        )

    if row is None:
        row = await connection.fetchrow(
            """
            select id, auth_user_id
            from user_profiles
            where auth_user_id = $1
              and status = 'active'
              and deleted_at is null
            limit 1
            """,
            auth.auth_user_id,
        )

    if row is None:
        raise errors.missing_profile()
    return UserProfileContext(id=row["id"], auth_user_id=row["auth_user_id"])


def _default_workspace_slug(auth_user_id: UUID) -> str:
    return f"workspace-{auth_user_id.hex[:16]}"


async def ensure_default_workspace_membership(
    user_profile: UserProfileContext,
    connection: asyncpg.Connection,
) -> WorkspaceMembershipContext:
    """Create a normal first workspace and active membership for a new user."""

    workspace_row = await connection.fetchrow(
        """
        insert into business_workspaces (name, slug, status)
        values ($1, $2, 'active')
        on conflict do nothing
        returning id, name, slug
        """,
        "Black Wings Workspace",
        _default_workspace_slug(user_profile.auth_user_id),
    )
    if workspace_row is None:
        workspace_row = await connection.fetchrow(
            """
            select id, name, slug
            from business_workspaces
            where slug = $1
              and status = 'active'
              and deleted_at is null
            limit 1
            """,
            _default_workspace_slug(user_profile.auth_user_id),
        )

    if workspace_row is None:
        raise errors.inactive_membership()

    membership_row = await connection.fetchrow(
        """
        insert into workspace_memberships (workspace_id, user_profile_id, status)
        values ($1, $2, 'active')
        on conflict do nothing
        returning id, workspace_id, user_profile_id
        """,
        workspace_row["id"],
        user_profile.id,
    )
    if membership_row is None:
        membership_row = await connection.fetchrow(
            """
            select id, workspace_id, user_profile_id
            from workspace_memberships
            where workspace_id = $1
              and user_profile_id = $2
              and status = 'active'
              and deleted_at is null
            limit 1
            """,
            workspace_row["id"],
            user_profile.id,
        )

    if membership_row is None:
        raise errors.inactive_membership()

    return await _workspace_membership_from_row(membership_row)


async def _workspace_membership_from_row(row) -> WorkspaceMembershipContext:
    return WorkspaceMembershipContext(
        id=row["id"],
        workspace_id=row["workspace_id"],
        user_profile_id=row["user_profile_id"],
    )


async def resolve_workspace_membership(
    user_profile: UserProfileContext,
    workspace_id: UUID,
    connection: asyncpg.Connection,
) -> WorkspaceMembershipContext:
    row = await connection.fetchrow(
        """
        select wm.id, wm.workspace_id, wm.user_profile_id
        from workspace_memberships wm
        join business_workspaces bw on bw.id = wm.workspace_id
        where wm.workspace_id = $1
          and wm.user_profile_id = $2
          and wm.status = 'active'
          and wm.deleted_at is null
          and bw.status = 'active'
          and bw.deleted_at is null
        limit 1
        """,
        workspace_id,
        user_profile.id,
    )
    if row is None:
        raise errors.inactive_membership()
    return await _workspace_membership_from_row(row)


async def resolve_current_workspace_membership(
    user_profile: UserProfileContext,
    connection: asyncpg.Connection,
) -> WorkspaceMembershipContext:
    rows = await connection.fetch(
        """
        select wm.id, wm.workspace_id, wm.user_profile_id
        from workspace_memberships wm
        join business_workspaces bw on bw.id = wm.workspace_id
        where wm.user_profile_id = $1
          and wm.status = 'active'
          and wm.deleted_at is null
          and bw.status = 'active'
          and bw.deleted_at is null
        order by
          case
            when nullif(trim(bw.name), '') is not null
             and nullif(trim(coalesce(bw.business_type, '')), '') is not null
             and nullif(trim(coalesce(bw.industry, '')), '') is not null
             and nullif(trim(coalesce(bw.team_size, '')), '') is not null
             and nullif(trim(coalesce(bw.location, '')), '') is not null
            then 0
            else 1
          end asc,
          wm.created_at desc,
          wm.id desc
        limit 1
        """,
        user_profile.id,
    )
    if not rows:
        return await ensure_default_workspace_membership(user_profile, connection)

    return await _workspace_membership_from_row(rows[0])


async def resolve_workspace_list(
    user_profile: UserProfileContext,
    connection: asyncpg.Connection,
) -> list[WorkspaceListItemContext]:
    rows = await connection.fetch(
        """
        select
          bw.id,
          bw.name,
          bw.slug
        from workspace_memberships wm
        join business_workspaces bw on bw.id = wm.workspace_id
        where wm.user_profile_id = $1
          and wm.status = 'active'
          and wm.deleted_at is null
          and bw.status = 'active'
          and bw.deleted_at is null
        order by bw.name asc, bw.id asc
        """,
        user_profile.id,
    )
    if not rows:
        await ensure_default_workspace_membership(user_profile, connection)
        rows = await connection.fetch(
            """
            select
              bw.id,
              bw.name,
              bw.slug
            from workspace_memberships wm
            join business_workspaces bw on bw.id = wm.workspace_id
            where wm.user_profile_id = $1
              and wm.status = 'active'
              and wm.deleted_at is null
              and bw.status = 'active'
              and bw.deleted_at is null
            order by bw.name asc, bw.id asc
            """,
            user_profile.id,
        )
    return [
        WorkspaceListItemContext(
            id=row["id"],
            name=row["name"],
            slug=row["slug"],
        )
        for row in rows
    ]


async def get_request_context(
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> RequestContext:
    """Resolve authenticated user profile without workspace context."""

    user_profile = await resolve_user_profile(auth, connection)
    return RequestContext(auth=auth, user_profile=user_profile)


async def build_workspace_request_context(
    workspace_id: UUID | None,
    auth: AuthContext,
    connection: asyncpg.Connection,
) -> RequestContext:
    """Resolve a trusted workspace request context for future routes."""

    user_profile = await resolve_user_profile(auth, connection)
    membership = (
        await resolve_workspace_membership(
            user_profile=user_profile,
            workspace_id=workspace_id,
            connection=connection,
        )
        if workspace_id is not None
        else await resolve_current_workspace_membership(
            user_profile=user_profile,
            connection=connection,
        )
    )
    return RequestContext(
        auth=auth,
        user_profile=user_profile,
        workspace_membership=membership,
    )
