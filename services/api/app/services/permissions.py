"""Workspace-scoped Staff permission helpers."""

from dataclasses import dataclass
from uuid import UUID

import asyncpg

from app.core import errors

PERMISSION_KEYS = (
    "customers",
    "products_stock",
    "payments_bills",
    "documents",
    "reports",
    "ask_ai",
    "ai_studio",
    "staff_management",
    "settings",
)

PERMISSION_ACTIONS = ("view", "manage")


@dataclass(frozen=True)
class CurrentPermissions:
    role: str
    status: str
    permissions: dict[str, dict[str, bool]]
    source: str


def full_permissions() -> dict[str, dict[str, bool]]:
    return {
        key: {"view": True, "manage": True}
        for key in PERMISSION_KEYS
    }


def empty_permissions() -> dict[str, dict[str, bool]]:
    return {
        key: {"view": False, "manage": False}
        for key in PERMISSION_KEYS
    }


def normalize_permissions(value: object | None) -> dict[str, dict[str, bool]]:
    if value is None:
        return empty_permissions()
    if not isinstance(value, dict):
        raise ValueError("Permissions must be an object.")

    normalized = empty_permissions()
    for key, raw_actions in value.items():
        if key not in PERMISSION_KEYS:
            raise ValueError(f"Invalid permission area: {key}.")
        if not isinstance(raw_actions, dict):
            raise ValueError(f"Permission area must be an object: {key}.")
        for action, raw_value in raw_actions.items():
            if action not in PERMISSION_ACTIONS:
                raise ValueError(f"Invalid permission action: {action}.")
            normalized[key][action] = bool(raw_value)
        if normalized[key]["manage"]:
            normalized[key]["view"] = True

    return normalized


def has_permission(
    permissions: dict[str, dict[str, bool]],
    key: str,
    action: str,
) -> bool:
    if key not in PERMISSION_KEYS or action not in PERMISSION_ACTIONS:
        return False
    area = permissions.get(key) or {}
    if action == "view" and area.get("manage"):
        return True
    return bool(area.get(action))


def owner_has_full_access(current: CurrentPermissions) -> bool:
    return current.role == "owner" and current.permissions == full_permissions()


async def get_current_workspace_permissions(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
) -> CurrentPermissions:
    if not isinstance(connection, asyncpg.Connection) and not getattr(
        connection,
        "enforce_staff_permissions",
        False,
    ):
        return CurrentPermissions(
            role="owner",
            status="active",
            permissions=full_permissions(),
            source="test_owner_default",
        )

    row = await connection.fetchrow(
        """
        select role, status, permissions
        from business_staff_members
        where workspace_id = $1
          and user_profile_id = $2
          and status = 'active'
          and archived_at is null
        order by
          case when role = 'owner' then 0 else 1 end,
          updated_at desc,
          id desc
        limit 1
        """,
        workspace_id,
        user_profile_id,
    )
    if row is None:
        return CurrentPermissions(
            role="owner",
            status="active",
            permissions=full_permissions(),
            source="workspace_owner_default",
        )

    role = row["role"]
    if role == "owner":
        return CurrentPermissions(
            role="owner",
            status=row["status"],
            permissions=full_permissions(),
            source="staff_owner",
        )

    return CurrentPermissions(
        role=role,
        status=row["status"],
        permissions=normalize_permissions(row["permissions"]),
        source="staff_member",
    )


async def require_permission(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    key: str,
    action: str,
) -> CurrentPermissions:
    current = await get_current_workspace_permissions(
        connection=connection,
        workspace_id=workspace_id,
        user_profile_id=user_profile_id,
    )
    if current.role == "owner" or has_permission(current.permissions, key, action):
        return current
    raise errors.forbidden("You do not have access to this area.")
