from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app


class FakeConnection:
    def __init__(self, fetchrow_results=None, fetch_results=None):
        self.fetchrow_results = list(fetchrow_results or [])
        self.fetch_results = list(fetch_results or [])
        self.calls = []

    async def fetchrow(self, query, *args):
        self.calls.append((query, args))
        if not self.fetchrow_results:
            return None
        return self.fetchrow_results.pop(0)

    async def fetch(self, query, *args):
        self.calls.append((query, args))
        if not self.fetch_results:
            return []
        return self.fetch_results.pop(0)


def clear_overrides():
    app.dependency_overrides.clear()


def verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id):
    return [
        {"id": profile_id, "auth_user_id": auth_user_id},
        {
            "id": membership_id,
            "workspace_id": workspace_id,
            "user_profile_id": profile_id,
        },
    ]


def money_row(transaction_id, *, status="paid", transaction_type="income"):
    return {
        "id": transaction_id,
        "type": transaction_type,
        "status": status,
        "amount": Decimal("1250.00"),
        "currency": "INR",
        "payment_method": "upi",
        "counterparty_name": "Amina Store",
        "counterparty_type": "customer",
        "category": "Daily collection",
        "note": "Manual payment record.",
        "transaction_date": date(2026, 6, 24),
        "due_date": None,
        "paid_at": datetime(2026, 6, 24, tzinfo=timezone.utc)
        if status == "paid"
        else None,
    }


def summary_row():
    return {
        "today_collection": Decimal("1250.00"),
        "today_expenses": Decimal("300.00"),
        "pending_from_customers": Decimal("900.00"),
        "supplier_dues": Decimal("450.00"),
        "month_collection": Decimal("5000.00"),
    }


def install_overrides(connection, auth_user_id):
    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection


def test_money_transactions_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/money/transactions")

    assert response.status_code == 401


def test_money_transactions_list_is_workspace_scoped_and_filterable():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    transaction_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=verified_context_connection(
            workspace_id,
            profile_id,
            auth_user_id,
            membership_id,
        ),
        fetch_results=[[money_row(transaction_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/money/transactions?type=income&status=paid&payment_method=upi&search=Amina",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["transactions"][0]["id"] == str(transaction_id)
    query, args = connection.calls[2]
    query = query.lower()
    assert "from money_transactions" in query
    assert "workspace_id = $1" in query
    assert "deleted_at is null" in query
    assert args[:4] == (workspace_id, "income", "paid", "upi")


def test_money_transaction_create_uses_verified_workspace_and_profile():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    transaction_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            money_row(transaction_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/money/transactions",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "type": "income",
            "status": "paid",
            "amount": "1250.00",
            "payment_method": "upi",
            "counterparty_name": "Amina Store",
            "counterparty_type": "customer",
            "category": "Daily collection",
            "note": "Manual payment record.",
            "transaction_date": "2026-06-24",
        },
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["id"] == str(transaction_id)
    insert_query, insert_args = connection.calls[2]
    assert "insert into money_transactions" in insert_query.lower()
    assert insert_args[0] == workspace_id
    assert insert_args[1] == profile_id


def test_money_transaction_update_is_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    transaction_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            money_row(transaction_id, transaction_type="expense"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        f"/api/v1/money/transactions/{transaction_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"amount": "300.00", "category": "Supplies"},
    )

    clear_overrides()
    assert response.status_code == 200
    update_query, update_args = connection.calls[2]
    query = update_query.lower()
    assert "update money_transactions" in query
    assert "workspace_id = $2" in query
    assert "deleted_at is null" in query
    assert update_args[0] == transaction_id
    assert update_args[1] == workspace_id


def test_money_transaction_soft_delete_is_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    transaction_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            money_row(transaction_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.delete(
        f"/api/v1/money/transactions/{transaction_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    delete_query, delete_args = connection.calls[2]
    query = delete_query.lower()
    assert "update money_transactions" in query
    assert "deleted_at = now()" in query
    assert "workspace_id = $2" in query
    assert delete_args == (transaction_id, workspace_id)


def test_money_transaction_mark_paid_is_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    transaction_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            money_row(transaction_id, status="paid", transaction_type="receivable"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        f"/api/v1/money/transactions/{transaction_id}/mark-paid",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    update_query, update_args = connection.calls[2]
    query = update_query.lower()
    assert "status = 'paid'" in query
    assert "paid_at = coalesce" in query
    assert "workspace_id = $2" in query
    assert update_args == (transaction_id, workspace_id)


def test_money_summary_totals_are_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            summary_row(),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/money/summary",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["today_collection"] == "1250.00"
    summary_query, summary_args = connection.calls[2]
    assert "from money_transactions" in summary_query.lower()
    assert "workspace_id = $1" in summary_query.lower()
    assert summary_args == (workspace_id,)


def test_money_cross_workspace_update_blocked():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    transaction_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            None,
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        f"/api/v1/money/transactions/{transaction_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"status": "cancelled"},
    )

    clear_overrides()
    assert response.status_code == 404
    update_query, update_args = connection.calls[2]
    assert "workspace_id = $2" in update_query.lower()
    assert update_args[0] == transaction_id
    assert update_args[1] == workspace_id
