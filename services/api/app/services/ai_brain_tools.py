"""Deterministic execution tools for confirmed Ask AI action plans.

These helpers only use validated action-plan payloads. They do not call an LLM.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re
from typing import Any
from uuid import UUID

import asyncpg


class AiBrainToolError(ValueError):
    """Safe validation error for action execution."""


@dataclass(frozen=True)
class AiBrainToolResult:
    entity_type: str
    entity_id: UUID
    message: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def as_history_result(self) -> dict[str, Any]:
        result = {
            "entity_type": self.entity_type,
            "entity_id": str(self.entity_id),
            "message": self.message,
        }
        result.update(self.metadata)
        return result


def _clean_text(value: object | None, *, max_length: int = 200) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(str(value).strip().split())
    if not cleaned:
        return None
    return cleaned[:max_length]


def _decimal_from_payload(value: object | None, *, field_name: str, required: bool = False) -> Decimal | None:
    if value in (None, ""):
        if required:
            raise AiBrainToolError(f"{field_name} is required.")
        return None
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise AiBrainToolError(f"{field_name} must be a valid number.") from exc
    if parsed < 0:
        raise AiBrainToolError(f"{field_name} cannot be negative.")
    return parsed


def _positive_decimal(value: object | None, *, field_name: str) -> Decimal:
    parsed = _decimal_from_payload(value, field_name=field_name, required=True)
    if parsed is None or parsed <= 0:
        raise AiBrainToolError(f"{field_name} must be greater than 0.")
    return parsed


def _price_to_minor(price: Decimal | None) -> int | None:
    if price is None:
        return None
    return int((price * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "product"


def _currency(value: object | None) -> str:
    cleaned = _clean_text(value, max_length=12)
    return (cleaned or "INR").upper()


def _payment_method(value: object | None) -> str:
    cleaned = (_clean_text(value, max_length=40) or "cash").lower()
    if cleaned in {"cash", "upi", "bank", "credit", "other"}:
        return cleaned
    return "other"


def _money_type(payload: dict[str, Any]) -> str:
    raw_value = payload.get("transaction_type", payload.get("type"))
    cleaned = (_clean_text(raw_value, max_length=80) or "").lower()
    if cleaned in {"income", "payment_received", "received", "payment"}:
        return "income"
    if cleaned in {"expense", "kharcha", "spent"}:
        return "expense"
    if cleaned in {"bill", "payable", "supplier_bill"}:
        return "payable"
    if cleaned in {"receivable", "customer_due"}:
        return "receivable"
    raise AiBrainToolError("Payment type is not clear.")


async def _find_product_for_update(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    product_name: str,
) -> tuple[UUID, str]:
    exact_rows = await connection.fetch(
        """
        select id, name
        from catalog_products
        where workspace_id = $1
          and deleted_at is null
          and lower(name) = lower($2)
        order by name
        limit 5
        """,
        workspace_id,
        product_name,
    )
    if len(exact_rows) == 1:
        return exact_rows[0]["id"], exact_rows[0]["name"]
    if len(exact_rows) > 1:
        raise AiBrainToolError("Multiple products match this name. Please be more specific.")

    close_rows = await connection.fetch(
        """
        select id, name
        from catalog_products
        where workspace_id = $1
          and deleted_at is null
          and name ilike '%' || $2 || '%'
        order by name
        limit 5
        """,
        workspace_id,
        product_name,
    )
    if len(close_rows) == 1:
        return close_rows[0]["id"], close_rows[0]["name"]
    if len(close_rows) > 1:
        raise AiBrainToolError("Multiple products match this name. Please be more specific.")
    raise AiBrainToolError("I could not find this product. Please check the product name.")


async def _find_customer_for_update(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    customer_name: str,
) -> tuple[UUID, str]:
    exact_rows = await connection.fetch(
        """
        select id, name
        from client_hub_clients
        where workspace_id = $1
          and deleted_at is null
          and archived_at is null
          and lower(name) = lower($2)
        order by name
        limit 5
        """,
        workspace_id,
        customer_name,
    )
    if len(exact_rows) == 1:
        return exact_rows[0]["id"], exact_rows[0]["name"]
    if len(exact_rows) > 1:
        raise AiBrainToolError("Multiple customers match this name. Please be more specific.")

    close_rows = await connection.fetch(
        """
        select id, name
        from client_hub_clients
        where workspace_id = $1
          and deleted_at is null
          and archived_at is null
          and name ilike '%' || $2 || '%'
        order by name
        limit 5
        """,
        workspace_id,
        customer_name,
    )
    if len(close_rows) == 1:
        return close_rows[0]["id"], close_rows[0]["name"]
    if len(close_rows) > 1:
        raise AiBrainToolError("Multiple customers match this name. Please be more specific.")
    raise AiBrainToolError("I could not find this customer. Please check the customer name.")


def _validate_email(value: str) -> str:
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
        raise AiBrainToolError("Email is not valid.")
    return value


async def execute_add_product(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    name = _clean_text(payload.get("name"), max_length=200)
    if not name:
        raise AiBrainToolError("Product name is required.")

    unit = _clean_text(payload.get("unit"), max_length=80) or "Piece"
    currency = _currency(payload.get("currency"))
    price = _decimal_from_payload(payload.get("price"), field_name="price")
    stock_quantity = _decimal_from_payload(payload.get("stock_quantity"), field_name="stock quantity") or Decimal("0")
    description = _clean_text(payload.get("description"), max_length=2000)
    slug = _slugify(name)

    row = await connection.fetchrow(
        """
        insert into catalog_products (
          workspace_id,
          name,
          slug,
          sku,
          description,
          type,
          status,
          unit,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, $3, null, $4, 'product', 'active', $5, $6, $6)
        returning id
        """,
        workspace_id,
        name,
        slug,
        description,
        unit,
        user_profile_id,
    )
    product_id = row["id"]

    amount_minor = _price_to_minor(price)
    if amount_minor is not None:
        await connection.fetchrow(
            """
            insert into catalog_prices (
              workspace_id,
              product_id,
              currency_code,
              amount_minor,
              price_type,
              status,
              created_by_profile_id,
              updated_by_profile_id
            )
            values ($1, $2, $3, $4, 'base', 'active', $5, $5)
            returning id
            """,
            workspace_id,
            product_id,
            currency,
            amount_minor,
            user_profile_id,
        )

    await connection.fetchrow(
        """
        insert into catalog_inventory (
          workspace_id,
          product_id,
          location_name,
          quantity_on_hand,
          low_stock_threshold,
          status,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, 'default', $3, 0, 'active', $4, $4)
        returning id
        """,
        workspace_id,
        product_id,
        stock_quantity,
        user_profile_id,
    )

    return AiBrainToolResult(
        entity_type="product",
        entity_id=product_id,
        message="Product added successfully.",
    )


async def execute_update_product_stock(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    product_name = _clean_text(payload.get("product_name"), max_length=200)
    if not product_name:
        raise AiBrainToolError("Product name is required.")
    stock_quantity = _decimal_from_payload(payload.get("stock_quantity"), field_name="stock quantity", required=True)
    if stock_quantity is None:
        raise AiBrainToolError("Stock quantity is required.")

    product_id, matched_name = await _find_product_for_update(
        connection=connection,
        workspace_id=workspace_id,
        product_name=product_name,
    )
    unit = _clean_text(payload.get("unit"), max_length=80)
    if unit:
        await connection.fetchrow(
            """
            update catalog_products
            set unit = $3, updated_by_profile_id = $4
            where id = $1
              and workspace_id = $2
              and deleted_at is null
            returning id
            """,
            product_id,
            workspace_id,
            unit,
            user_profile_id,
        )

    await connection.fetchrow(
        """
        update catalog_inventory
        set deleted_at = now(), updated_by_profile_id = $3
        where workspace_id = $1
          and product_id = $2
          and location_name = 'default'
          and deleted_at is null
        returning id
        """,
        workspace_id,
        product_id,
        user_profile_id,
    )
    await connection.fetchrow(
        """
        insert into catalog_inventory (
          workspace_id,
          product_id,
          location_name,
          quantity_on_hand,
          low_stock_threshold,
          status,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, 'default', $3, 0, 'active', $4, $4)
        returning id
        """,
        workspace_id,
        product_id,
        stock_quantity,
        user_profile_id,
    )

    return AiBrainToolResult(
        entity_type="product",
        entity_id=product_id,
        message="Product stock updated successfully.",
        metadata={
            "action": "stock_updated",
            "product_name": matched_name,
        },
    )


async def execute_update_product_price(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    product_name = _clean_text(payload.get("product_name"), max_length=200)
    if not product_name:
        raise AiBrainToolError("Product name is required.")
    price = _decimal_from_payload(payload.get("price"), field_name="price", required=True)
    if price is None:
        raise AiBrainToolError("Price is required.")

    product_id, matched_name = await _find_product_for_update(
        connection=connection,
        workspace_id=workspace_id,
        product_name=product_name,
    )
    currency = _currency(payload.get("currency"))
    amount_minor = _price_to_minor(price)
    await connection.fetchrow(
        """
        update catalog_prices
        set status = 'inactive', deleted_at = now(), updated_by_profile_id = $3
        where workspace_id = $1
          and product_id = $2
          and price_type = 'base'
          and deleted_at is null
        returning id
        """,
        workspace_id,
        product_id,
        user_profile_id,
    )
    await connection.fetchrow(
        """
        insert into catalog_prices (
          workspace_id,
          product_id,
          currency_code,
          amount_minor,
          price_type,
          status,
          created_by_profile_id,
          updated_by_profile_id
        )
        values ($1, $2, $3, $4, 'base', 'active', $5, $5)
        returning id
        """,
        workspace_id,
        product_id,
        currency,
        amount_minor,
        user_profile_id,
    )

    return AiBrainToolResult(
        entity_type="product",
        entity_id=product_id,
        message="Product price updated successfully.",
        metadata={
            "action": "price_updated",
            "product_name": matched_name,
        },
    )


async def execute_add_customer(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    name = _clean_text(payload.get("name"), max_length=200)
    if not name:
        raise AiBrainToolError("Customer name is required.")

    row = await connection.fetchrow(
        """
        insert into client_hub_clients (
          workspace_id,
          created_by,
          name,
          type,
          phone,
          email,
          company,
          status,
          follow_up_status,
          notes
        )
        values ($1, $2, $3, 'customer', $4, $5, null, 'active', 'none', $6)
        returning id
        """,
        workspace_id,
        user_profile_id,
        name,
        _clean_text(payload.get("phone"), max_length=80),
        _clean_text(payload.get("email"), max_length=254),
        _clean_text(payload.get("notes") or payload.get("address"), max_length=4000),
    )

    return AiBrainToolResult(
        entity_type="customer",
        entity_id=row["id"],
        message="Customer added successfully.",
    )


async def execute_update_customer_phone(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    return await _execute_update_customer_field(
        connection=connection,
        workspace_id=workspace_id,
        user_profile_id=user_profile_id,
        payload=payload,
        field="phone",
        message="Customer phone updated successfully.",
    )


async def execute_update_customer_email(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    return await _execute_update_customer_field(
        connection=connection,
        workspace_id=workspace_id,
        user_profile_id=user_profile_id,
        payload=payload,
        field="email",
        message="Customer email updated successfully.",
    )


async def execute_update_customer_address(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    return await _execute_update_customer_field(
        connection=connection,
        workspace_id=workspace_id,
        user_profile_id=user_profile_id,
        payload=payload,
        field="address",
        message="Customer address updated successfully.",
    )


async def execute_update_customer_notes(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    return await _execute_update_customer_field(
        connection=connection,
        workspace_id=workspace_id,
        user_profile_id=user_profile_id,
        payload=payload,
        field="notes",
        message="Customer notes updated successfully.",
    )


async def _execute_update_customer_field(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
    field: str,
    message: str,
) -> AiBrainToolResult:
    customer_name = _clean_text(payload.get("customer_name"), max_length=200)
    value = _clean_text(payload.get("value"), max_length=4000 if field in {"address", "notes"} else 254)
    if not customer_name:
        raise AiBrainToolError("Customer name is required.")
    if not value:
        raise AiBrainToolError("New customer detail is required.")
    if field == "email":
        value = _validate_email(value)

    customer_id, matched_name = await _find_customer_for_update(
        connection=connection,
        workspace_id=workspace_id,
        customer_name=customer_name,
    )
    phone = value if field == "phone" else None
    email = value if field == "email" else None
    notes = value if field in {"address", "notes"} else None

    row = await connection.fetchrow(
        """
        update client_hub_clients
        set
          phone = case when $3::boolean then $4 else phone end,
          email = case when $5::boolean then $6 else email end,
          notes = case when $7::boolean then $8 else notes end
        where id = $1
          and workspace_id = $2
          and deleted_at is null
          and archived_at is null
        returning id
        """,
        customer_id,
        workspace_id,
        field == "phone",
        phone,
        field == "email",
        email,
        field in {"address", "notes"},
        notes,
    )
    if row is None:
        raise AiBrainToolError("I could not find this customer. Please check the customer name.")

    return AiBrainToolResult(
        entity_type="customer",
        entity_id=customer_id,
        message=message,
        metadata={
            "action": "customer_updated",
            "customer_name": matched_name,
            "field": field,
        },
    )


async def execute_add_payment(
    *,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
    payload: dict[str, Any],
) -> AiBrainToolResult:
    amount = _positive_decimal(payload.get("amount"), field_name="amount")
    transaction_type = _money_type(payload)
    currency = _currency(payload.get("currency"))
    payment_method = _payment_method(payload.get("payment_method"))
    counterparty_name = _clean_text(
        payload.get("customer_name") or payload.get("supplier_name") or payload.get("counterparty_name"),
        max_length=200,
    )
    counterparty_type = None
    if payload.get("customer_name"):
        counterparty_type = "customer"
    elif payload.get("supplier_name") or transaction_type == "payable":
        counterparty_type = "supplier"
    status = "pending" if transaction_type in {"receivable", "payable"} else "paid"

    row = await connection.fetchrow(
        """
        insert into money_transactions (
          workspace_id, created_by, type, status, amount, currency,
          payment_method, counterparty_name, counterparty_type, category,
          note, transaction_date, due_date, paid_at
        )
        values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, null,
                case when $4 = 'paid' then now() else null end)
        returning id
        """,
        workspace_id,
        user_profile_id,
        transaction_type,
        status,
        amount,
        currency,
        payment_method,
        counterparty_name,
        counterparty_type,
        _clean_text(payload.get("category"), max_length=120),
        _clean_text(payload.get("notes") or payload.get("note"), max_length=1000),
        date.today(),
    )

    if transaction_type == "expense":
        message = "Expense added successfully."
    elif transaction_type == "payable":
        message = "Bill added successfully."
    else:
        message = "Payment added successfully."

    return AiBrainToolResult(
        entity_type="payment",
        entity_id=row["id"],
        message=message,
    )
