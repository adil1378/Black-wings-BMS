"""Read-only business memory helpers for Ask AI."""

from __future__ import annotations

from decimal import Decimal
from typing import Any
from uuid import UUID

import asyncpg


def _money(value: Any) -> str:
    amount = Decimal(str(value or "0"))
    if amount == amount.to_integral():
        return f"₹{amount:,.0f}"
    return f"₹{amount:,.2f}"


def _row_value(row, key: str, default=None):
    try:
        return row[key]
    except (KeyError, TypeError):
        return default


def _title_action(value: str) -> str:
    return value.replace("_", " ").title()


def _action_label(row) -> str:
    result = _row_value(row, "result", {}) or {}
    if isinstance(result, str):
        result = {}
    entity_type = result.get("entity_type") if isinstance(result, dict) else None
    action_type = _row_value(row, "action_type", "")
    if entity_type:
        return entity_type.title()
    if action_type.startswith("add_"):
        return action_type.removeprefix("add_").replace("_", " ").title()
    return _title_action(action_type)


def _action_message(row) -> str:
    result = _row_value(row, "result", {}) or {}
    if isinstance(result, dict):
        message = result.get("message")
        if isinstance(message, str) and message:
            return message
    return _title_action(_row_value(row, "action_type", "action"))


async def get_today_payment_summary(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
) -> str:
    row = await connection.fetchrow(
        """
        select
          coalesce(sum(amount) filter (
            where type = 'income'
              and status = 'paid'
              and transaction_date = current_date
          ), 0) as payment_received,
          coalesce(sum(amount) filter (
            where type = 'expense'
              and status = 'paid'
              and transaction_date = current_date
          ), 0) as expenses,
          coalesce(sum(amount) filter (
            where type = 'payable'
              and status = 'pending'
              and transaction_date = current_date
          ), 0) as bills
        from money_transactions
        where workspace_id = $1
          and deleted_at is null
        """,
        workspace_id,
    )
    payment_received = _row_value(row, "payment_received", 0)
    expenses = _row_value(row, "expenses", 0)
    bills = _row_value(row, "bills", 0)
    if Decimal(str(payment_received or "0")) == 0 and Decimal(str(expenses or "0")) == 0 and Decimal(str(bills or "0")) == 0:
        return "No payment records found for today."
    return (
        "Today's payment summary:\n"
        f"- Payment received: {_money(payment_received)}\n"
        f"- Expenses: {_money(expenses)}\n"
        f"- Bills: {_money(bills)}"
    )


async def get_low_stock_products(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
) -> str:
    rows = await connection.fetch(
        """
        select p.name, p.unit, inv.quantity_on_hand, inv.low_stock_threshold
        from catalog_products p
        join catalog_inventory inv
          on inv.product_id = p.id
         and inv.workspace_id = p.workspace_id
         and inv.location_name = 'default'
         and inv.deleted_at is null
        where p.workspace_id = $1
          and p.deleted_at is null
          and p.status <> 'archived'
          and inv.quantity_on_hand <= greatest(inv.low_stock_threshold, 0)
        order by inv.quantity_on_hand asc, p.name asc
        limit 10
        """,
        workspace_id,
    )
    if not rows:
        return "No low stock products found."
    lines = [
        f"- {row['name']}: {row['quantity_on_hand']} {row['unit']} left"
        for row in rows
    ]
    return "Low stock products:\n" + "\n".join(lines)


async def get_customer_count(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
) -> str:
    count = await connection.fetchval(
        """
        select count(*)
        from client_hub_clients
        where workspace_id = $1
          and type = 'customer'
          and deleted_at is null
          and archived_at is null
        """,
        workspace_id,
    )
    return f"You have {int(count or 0)} customers."


async def get_product_count(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
) -> str:
    count = await connection.fetchval(
        """
        select count(*)
        from catalog_products
        where workspace_id = $1
          and deleted_at is null
          and status <> 'archived'
        """,
        workspace_id,
    )
    return f"You have {int(count or 0)} products."


async def get_recent_ai_actions(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
) -> str:
    rows = await connection.fetch(
        """
        select action_type, status, result, created_at, executed_at
        from ai_action_history
        where workspace_id = $1
        order by created_at desc, id desc
        limit 5
        """,
        workspace_id,
    )
    if not rows:
        return "No recent AI actions found."
    lines = [
        f"- {_action_label(row)}: {_action_message(row)} ({row['status']})"
        for row in rows
    ]
    return "Latest AI actions:\n" + "\n".join(lines)


async def get_today_ai_actions(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
) -> str:
    rows = await connection.fetch(
        """
        select action_type, status, result, created_at, executed_at
        from ai_action_history
        where workspace_id = $1
          and status = 'executed'
          and coalesce(executed_at, created_at)::date = current_date
        order by coalesce(executed_at, created_at) desc, id desc
        limit 10
        """,
        workspace_id,
    )
    if not rows:
        return "No records found for today."
    lines = [
        f"- {_action_label(row)}: {_action_message(row)}"
        for row in rows
    ]
    return "Today you added:\n" + "\n".join(lines)


async def get_current_preferences_summary(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
) -> str:
    row = await connection.fetchrow(
        """
        select
          coalesce(u.language, 'english') as language,
          coalesce(w.currency, 'INR') as currency
        from (select $1::uuid as user_profile_id, $2::uuid as workspace_id) scope
        left join user_app_preferences u
          on u.user_profile_id = scope.user_profile_id
        left join workspace_app_preferences w
          on w.workspace_id = scope.workspace_id
        """,
        user_profile_id,
        workspace_id,
    )
    return (
        "Current app preferences:\n"
        f"- Language: {_row_value(row, 'language', 'english')}\n"
        f"- Currency: {_row_value(row, 'currency', 'INR')}"
    )
