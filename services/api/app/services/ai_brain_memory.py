"""Database-backed memory helpers for Ask AI action plans."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
from typing import Any
from uuid import UUID

import asyncpg

from app.services.ai_brain_planner import AiBrainActionPlan

DEFAULT_ACTION_PLAN_TTL_MINUTES = 15


def _json_dumps(value: Any) -> str:
    return json.dumps(value, default=str)


def _jsonb_arg(connection: asyncpg.Connection, value: Any) -> Any:
    if isinstance(connection, asyncpg.Connection):
        return _json_dumps(value)
    return value


def _json_object(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, str):
        try:
            decoded = json.loads(value)
        except json.JSONDecodeError:
            return {}
        return decoded if isinstance(decoded, dict) else {}
    return dict(value) if isinstance(value, dict) else {}


def _json_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, str):
        try:
            decoded = json.loads(value)
        except json.JSONDecodeError:
            return []
        return decoded if isinstance(decoded, list) else []
    return list(value) if isinstance(value, list) else []


@dataclass(frozen=True)
class StoredActionPlan:
    id: UUID
    workspace_id: UUID
    user_profile_id: UUID
    conversation_id: str | None
    action_type: str
    permission_key: str
    permission_action: str
    payload: dict[str, Any]
    preview_summary: str
    missing_details: list[str]
    confirmation_level: str
    status: str
    expires_at: datetime
    confirmed_at: datetime | None
    cancelled_at: datetime | None
    created_at: datetime
    updated_at: datetime

    @property
    def is_expired(self) -> bool:
        return self.expires_at <= datetime.now(timezone.utc)


def _row_to_action_plan(row) -> StoredActionPlan:
    return StoredActionPlan(
        id=row["id"],
        workspace_id=row["workspace_id"],
        user_profile_id=row["user_profile_id"],
        conversation_id=row["conversation_id"],
        action_type=row["action_type"],
        permission_key=row["permission_key"],
        permission_action=row["permission_action"],
        payload=_json_object(row["payload"]),
        preview_summary=row["preview_summary"],
        missing_details=[str(item) for item in _json_list(row["missing_details"])],
        confirmation_level=row["confirmation_level"],
        status=row["status"],
        expires_at=row["expires_at"],
        confirmed_at=row["confirmed_at"],
        cancelled_at=row["cancelled_at"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


async def create_action_plan(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    conversation_id: str | None,
    plan: AiBrainActionPlan,
    ttl_minutes: int = DEFAULT_ACTION_PLAN_TTL_MINUTES,
) -> StoredActionPlan:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)
    row = await connection.fetchrow(
        """
        insert into ai_action_plans (
          workspace_id,
          user_profile_id,
          conversation_id,
          action_type,
          permission_key,
          permission_action,
          payload,
          preview_summary,
          missing_details,
          confirmation_level,
          status,
          expires_at
        )
        values ($1, $2, $3, $4, $5, $6, $7::jsonb, $8, $9::jsonb, $10, 'pending', $11)
        returning id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        """,
        workspace_id,
        user_profile_id,
        conversation_id,
        plan.action_type,
        plan.permission_key,
        plan.permission_action,
        _jsonb_arg(connection, plan.payload),
        plan.summary,
        _jsonb_arg(connection, plan.missing_details),
        plan.confirmation_level,
        expires_at,
    )
    return _row_to_action_plan(row)


async def get_action_plan(
    *,
    connection: asyncpg.Connection,
    action_plan_id: UUID,
    workspace_id: UUID,
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        select id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        from ai_action_plans
        where id = $1
          and workspace_id = $2
        limit 1
        """,
        action_plan_id,
        workspace_id,
    )
    return _row_to_action_plan(row) if row else None


async def get_latest_pending_action_plan_for_conversation(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    conversation_id: str | None,
    action_types: tuple[str, ...] = (
        "add_product",
        "add_customer",
        "add_payment",
        "update_product_stock",
        "update_product_price",
        "update_customer_phone",
        "update_customer_email",
        "update_customer_address",
        "update_customer_notes",
    ),
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        select id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        from ai_action_plans
        where workspace_id = $1
          and user_profile_id = $2
          and (
            ($3::text is null and conversation_id is null)
            or conversation_id = $3
          )
          and status = 'pending'
          and expires_at > now()
          and action_type = any($4::text[])
        order by updated_at desc, created_at desc, id desc
        limit 1
        """,
        workspace_id,
        user_profile_id,
        conversation_id,
        list(action_types),
    )
    return _row_to_action_plan(row) if row else None


async def update_action_plan_payload(
    *,
    connection: asyncpg.Connection,
    action_plan_id: UUID,
    workspace_id: UUID,
    payload: dict[str, Any],
    missing_details: list[str],
    preview_summary: str,
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        update ai_action_plans
        set payload = $3::jsonb,
            missing_details = $4::jsonb,
            preview_summary = $5,
            updated_at = now()
        where id = $1
          and workspace_id = $2
          and status = 'pending'
          and expires_at > now()
        returning id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        """,
        action_plan_id,
        workspace_id,
        _jsonb_arg(connection, payload),
        _jsonb_arg(connection, missing_details),
        preview_summary,
    )
    return _row_to_action_plan(row) if row else None


async def expire_old_pending_plans_if_needed(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
) -> None:
    await connection.fetchrow(
        """
        update ai_action_plans
        set status = 'expired',
            updated_at = now()
        where workspace_id = $1
          and user_profile_id = $2
          and status = 'pending'
          and expires_at <= now()
        returning id
        """,
        workspace_id,
        user_profile_id,
    )


async def mark_action_confirmed(
    *,
    connection: asyncpg.Connection,
    action_plan_id: UUID,
    workspace_id: UUID,
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        update ai_action_plans
        set status = 'confirmed',
            confirmed_at = coalesce(confirmed_at, now())
        where id = $1
          and workspace_id = $2
          and status = 'pending'
        returning id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        """,
        action_plan_id,
        workspace_id,
    )
    return _row_to_action_plan(row) if row else None


async def mark_action_cancelled(
    *,
    connection: asyncpg.Connection,
    action_plan_id: UUID,
    workspace_id: UUID,
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        update ai_action_plans
        set status = 'cancelled',
            cancelled_at = coalesce(cancelled_at, now())
        where id = $1
          and workspace_id = $2
          and status = 'pending'
        returning id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        """,
        action_plan_id,
        workspace_id,
    )
    return _row_to_action_plan(row) if row else None


async def mark_action_executed(
    *,
    connection: asyncpg.Connection,
    action_plan_id: UUID,
    workspace_id: UUID,
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        update ai_action_plans
        set status = 'executed',
            updated_at = now()
        where id = $1
          and workspace_id = $2
          and status = 'confirmed'
        returning id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        """,
        action_plan_id,
        workspace_id,
    )
    return _row_to_action_plan(row) if row else None


async def mark_action_failed(
    *,
    connection: asyncpg.Connection,
    action_plan_id: UUID,
    workspace_id: UUID,
) -> StoredActionPlan | None:
    row = await connection.fetchrow(
        """
        update ai_action_plans
        set status = 'failed',
            updated_at = now()
        where id = $1
          and workspace_id = $2
          and status = 'confirmed'
        returning id, workspace_id, user_profile_id, conversation_id, action_type,
          permission_key, permission_action, payload, preview_summary, missing_details,
          confirmation_level, status, expires_at, confirmed_at, cancelled_at,
          created_at, updated_at
        """,
        action_plan_id,
        workspace_id,
    )
    return _row_to_action_plan(row) if row else None


async def record_action_history(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    action_type: str,
    permission_key: str,
    permission_action: str,
    payload: dict[str, Any],
    status: str,
    action_plan_id: UUID | None = None,
    result: dict[str, Any] | None = None,
    error_message: str | None = None,
    confirmed_at: datetime | None = None,
    executed_at: datetime | None = None,
) -> UUID:
    row = await connection.fetchrow(
        """
        insert into ai_action_history (
          workspace_id,
          user_profile_id,
          action_plan_id,
          action_type,
          permission_key,
          permission_action,
          payload,
          status,
          result,
          error_message,
          confirmed_at,
          executed_at
        )
        values ($1, $2, $3, $4, $5, $6, $7::jsonb, $8, $9::jsonb, $10, $11, $12)
        returning id
        """,
        workspace_id,
        user_profile_id,
        action_plan_id,
        action_type,
        permission_key,
        permission_action,
        _jsonb_arg(connection, payload),
        status,
        _jsonb_arg(connection, result),
        error_message,
        confirmed_at,
        executed_at,
    )
    return row["id"]
