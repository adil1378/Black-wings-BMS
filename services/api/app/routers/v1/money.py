"""Workspace-scoped Money / Payments routes."""

from datetime import date, datetime, timezone
from decimal import Decimal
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

router = APIRouter(prefix="/api/v1/money", tags=["money"])

TRANSACTION_TYPES = "^(income|expense|receivable|payable)$"
TRANSACTION_STATUSES = "^(paid|pending|failed|cancelled)$"
PAYMENT_METHODS = "^(cash|upi|bank|credit|other)$"
COUNTERPARTY_TYPES = "^(customer|supplier|other)$"


class MoneyWorkspaceSummary(BaseModel):
    id: UUID


class MoneyTransactionSummary(BaseModel):
    id: UUID
    type: str
    status: str
    amount: Decimal
    currency: str
    payment_method: str
    counterparty_name: str | None
    counterparty_type: str | None
    category: str | None
    note: str | None
    transaction_date: date
    due_date: date | None
    paid_at: datetime | None


class MoneyTransactionListResponse(BaseModel):
    workspace: MoneyWorkspaceSummary
    transactions: list[MoneyTransactionSummary]


class MoneySummaryResponse(BaseModel):
    workspace: MoneyWorkspaceSummary
    today_collection: Decimal
    today_expenses: Decimal
    pending_from_customers: Decimal
    supplier_dues: Decimal
    month_collection: Decimal


class MoneyTransactionCreateRequest(BaseModel):
    type: str = Field(pattern=TRANSACTION_TYPES)
    status: str = Field(default="paid", pattern=TRANSACTION_STATUSES)
    amount: Decimal = Field(ge=0)
    currency: str = Field(default="INR", min_length=1, max_length=12)
    payment_method: str = Field(default="cash", pattern=PAYMENT_METHODS)
    counterparty_name: str | None = Field(default=None, max_length=200)
    counterparty_type: str | None = Field(default=None, pattern=COUNTERPARTY_TYPES)
    category: str | None = Field(default=None, max_length=120)
    note: str | None = Field(default=None, max_length=1000)
    transaction_date: date
    due_date: date | None = None


class MoneyTransactionUpdateRequest(BaseModel):
    type: str | None = Field(default=None, pattern=TRANSACTION_TYPES)
    status: str | None = Field(default=None, pattern=TRANSACTION_STATUSES)
    amount: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=1, max_length=12)
    payment_method: str | None = Field(default=None, pattern=PAYMENT_METHODS)
    counterparty_name: str | None = Field(default=None, max_length=200)
    counterparty_type: str | None = Field(default=None, pattern=COUNTERPARTY_TYPES)
    category: str | None = Field(default=None, max_length=120)
    note: str | None = Field(default=None, max_length=1000)
    transaction_date: date | None = None
    due_date: date | None = None


def _transaction_from_row(row) -> MoneyTransactionSummary:
    return MoneyTransactionSummary(
        id=row["id"],
        type=row["type"],
        status=row["status"],
        amount=row["amount"],
        currency=row["currency"],
        payment_method=row["payment_method"],
        counterparty_name=row["counterparty_name"],
        counterparty_type=row["counterparty_type"],
        category=row["category"],
        note=row["note"],
        transaction_date=row["transaction_date"],
        due_date=row["due_date"],
        paid_at=row["paid_at"],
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


async def _require_money_permission(context, connection: asyncpg.Connection, action: str) -> None:
    await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key="payments_bills",
        action=action,
    )


@router.get("/transactions", response_model=MoneyTransactionListResponse)
async def list_money_transactions(
    type_filter: str | None = Query(default=None, alias="type", pattern=TRANSACTION_TYPES),
    status_filter: str | None = Query(default=None, alias="status", pattern=TRANSACTION_STATUSES),
    payment_method: str | None = Query(default=None, pattern=PAYMENT_METHODS),
    date_from: date | None = None,
    date_to: date | None = None,
    search: str | None = Query(default=None, max_length=120),
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> MoneyTransactionListResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_money_permission(context, connection, "view")
    resolved_workspace_id = context.workspace_membership.workspace_id
    rows = await connection.fetch(
        """
        select id, type, status, amount, currency, payment_method,
               counterparty_name, counterparty_type, category, note,
               transaction_date, due_date, paid_at
        from money_transactions
        where workspace_id = $1
          and deleted_at is null
          and ($2::text is null or type = $2)
          and ($3::text is null or status = $3)
          and ($4::text is null or payment_method = $4)
          and ($5::date is null or transaction_date >= $5)
          and ($6::date is null or transaction_date <= $6)
          and (
            $7::text is null
            or coalesce(counterparty_name, '') ilike '%' || $7 || '%'
            or coalesce(category, '') ilike '%' || $7 || '%'
            or coalesce(note, '') ilike '%' || $7 || '%'
          )
        order by transaction_date desc, updated_at desc, id desc
        """,
        resolved_workspace_id,
        type_filter,
        status_filter,
        payment_method,
        date_from,
        date_to,
        search.strip() if search and search.strip() else None,
    )
    return MoneyTransactionListResponse(
        workspace=MoneyWorkspaceSummary(id=resolved_workspace_id),
        transactions=[_transaction_from_row(row) for row in rows],
    )


@router.post("/transactions", response_model=MoneyTransactionSummary)
async def create_money_transaction(
    payload: MoneyTransactionCreateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> MoneyTransactionSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_money_permission(context, connection, "manage")
    row = await connection.fetchrow(
        """
        insert into money_transactions (
          workspace_id, created_by, type, status, amount, currency,
          payment_method, counterparty_name, counterparty_type, category,
          note, transaction_date, due_date, paid_at
        )
        values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13,
                case when $4 = 'paid' then now() else null end)
        returning id, type, status, amount, currency, payment_method,
                  counterparty_name, counterparty_type, category, note,
                  transaction_date, due_date, paid_at
        """,
        context.workspace_membership.workspace_id,
        context.user_profile.id,
        payload.type,
        payload.status,
        payload.amount,
        payload.currency,
        payload.payment_method,
        payload.counterparty_name,
        payload.counterparty_type,
        payload.category,
        payload.note,
        payload.transaction_date,
        payload.due_date,
    )
    return _transaction_from_row(row)


@router.patch("/transactions/{transaction_id}", response_model=MoneyTransactionSummary)
async def update_money_transaction(
    transaction_id: UUID,
    payload: MoneyTransactionUpdateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> MoneyTransactionSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_money_permission(context, connection, "manage")
    provided_fields = payload.model_fields_set
    row = await connection.fetchrow(
        """
        update money_transactions
        set
          type = case when $3::boolean then $4 else type end,
          status = case when $5::boolean then $6 else status end,
          amount = case when $7::boolean then $8 else amount end,
          currency = case when $9::boolean then $10 else currency end,
          payment_method = case when $11::boolean then $12 else payment_method end,
          counterparty_name = case when $13::boolean then $14 else counterparty_name end,
          counterparty_type = case when $15::boolean then $16 else counterparty_type end,
          category = case when $17::boolean then $18 else category end,
          note = case when $19::boolean then $20 else note end,
          transaction_date = case when $21::boolean then $22 else transaction_date end,
          due_date = case when $23::boolean then $24 else due_date end,
          paid_at = case
            when $5::boolean and $6 = 'paid' and paid_at is null then now()
            when $5::boolean and $6 <> 'paid' then null
            else paid_at
          end
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, type, status, amount, currency, payment_method,
                  counterparty_name, counterparty_type, category, note,
                  transaction_date, due_date, paid_at
        """,
        transaction_id,
        context.workspace_membership.workspace_id,
        "type" in provided_fields,
        payload.type,
        "status" in provided_fields,
        payload.status,
        "amount" in provided_fields,
        payload.amount,
        "currency" in provided_fields,
        payload.currency,
        "payment_method" in provided_fields,
        payload.payment_method,
        "counterparty_name" in provided_fields,
        payload.counterparty_name,
        "counterparty_type" in provided_fields,
        payload.counterparty_type,
        "category" in provided_fields,
        payload.category,
        "note" in provided_fields,
        payload.note,
        "transaction_date" in provided_fields,
        payload.transaction_date,
        "due_date" in provided_fields,
        payload.due_date,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _transaction_from_row(row)


@router.delete("/transactions/{transaction_id}", response_model=MoneyTransactionSummary)
async def delete_money_transaction(
    transaction_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> MoneyTransactionSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_money_permission(context, connection, "manage")
    row = await connection.fetchrow(
        """
        update money_transactions
        set deleted_at = now()
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, type, status, amount, currency, payment_method,
                  counterparty_name, counterparty_type, category, note,
                  transaction_date, due_date, paid_at
        """,
        transaction_id,
        context.workspace_membership.workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _transaction_from_row(row)


@router.patch("/transactions/{transaction_id}/mark-paid", response_model=MoneyTransactionSummary)
async def mark_money_transaction_paid(
    transaction_id: UUID,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> MoneyTransactionSummary:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_money_permission(context, connection, "manage")
    row = await connection.fetchrow(
        """
        update money_transactions
        set status = 'paid',
            paid_at = coalesce(paid_at, now())
        where id = $1
          and workspace_id = $2
          and deleted_at is null
        returning id, type, status, amount, currency, payment_method,
                  counterparty_name, counterparty_type, category, note,
                  transaction_date, due_date, paid_at
        """,
        transaction_id,
        context.workspace_membership.workspace_id,
    )
    if row is None:
        raise errors.invalid_workspace()
    return _transaction_from_row(row)


@router.get("/summary", response_model=MoneySummaryResponse)
async def get_money_summary(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> MoneySummaryResponse:
    context = await _resolve_workspace(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    await _require_money_permission(context, connection, "view")
    resolved_workspace_id = context.workspace_membership.workspace_id
    row = await connection.fetchrow(
        """
        select
          coalesce(sum(amount) filter (
            where type = 'income'
              and status = 'paid'
              and transaction_date = current_date
          ), 0) as today_collection,
          coalesce(sum(amount) filter (
            where type = 'expense'
              and status = 'paid'
              and transaction_date = current_date
          ), 0) as today_expenses,
          coalesce(sum(amount) filter (
            where type = 'receivable'
              and status = 'pending'
          ), 0) as pending_from_customers,
          coalesce(sum(amount) filter (
            where type = 'payable'
              and status = 'pending'
          ), 0) as supplier_dues,
          coalesce(sum(amount) filter (
            where type = 'income'
              and status = 'paid'
              and transaction_date >= date_trunc('month', current_date)::date
              and transaction_date < (date_trunc('month', current_date) + interval '1 month')::date
          ), 0) as month_collection
        from money_transactions
        where workspace_id = $1
          and deleted_at is null
        """,
        resolved_workspace_id,
    )
    return MoneySummaryResponse(
        workspace=MoneyWorkspaceSummary(id=resolved_workspace_id),
        today_collection=row["today_collection"],
        today_expenses=row["today_expenses"],
        pending_from_customers=row["pending_from_customers"],
        supplier_dues=row["supplier_dues"],
        month_collection=row["month_collection"],
    )
