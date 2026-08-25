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
        self.enforce_staff_permissions = True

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


def install_overrides(connection, auth_user_id):
    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection


def context_rows(workspace_id, profile_id, auth_user_id, membership_id):
    return [
        {"id": profile_id, "auth_user_id": auth_user_id},
        {
            "id": membership_id,
            "workspace_id": workspace_id,
            "user_profile_id": profile_id,
        },
    ]


def staff_permission_row(permissions):
    return {
        "role": "staff",
        "status": "active",
        "permissions": permissions,
    }


def client_row(client_id):
    return {
        "id": client_id,
        "name": "Royal Hotel",
        "type": "customer",
        "phone": "9999999999",
        "email": None,
        "company": "Royal Hotel",
        "status": "active",
        "follow_up_status": "none",
        "notes": None,
    }


def money_row(transaction_id):
    return {
        "id": transaction_id,
        "type": "income",
        "status": "paid",
        "amount": Decimal("100.00"),
        "currency": "INR",
        "payment_method": "cash",
        "counterparty_name": "Royal Hotel",
        "counterparty_type": "customer",
        "category": "Daily payment",
        "note": None,
        "transaction_date": date(2026, 7, 4),
        "due_date": None,
        "paid_at": datetime(2026, 7, 4, tzinfo=timezone.utc),
    }


def product_row(product_id):
    return {
        "id": product_id,
        "name": "Fresh Chicken",
        "slug": "fresh-chicken",
        "sku": None,
        "description": None,
        "type": "product",
        "status": "active",
        "unit": "kg",
        "amount_minor": None,
        "currency_code": None,
        "quantity_on_hand": Decimal("10"),
        "low_stock_threshold": Decimal("2"),
        "category_ids": [],
        "category_names": [],
    }


def document_row(document_id):
    return {
        "id": document_id,
        "title": None,
        "category": "Business Documents",
        "file_name": "notes.txt",
        "content_type": "text/plain",
        "size_bytes": 12,
        "status": "ready",
        "created_at": datetime(2026, 7, 4, tzinfo=timezone.utc),
    }


def test_staff_with_customers_view_can_list_but_cannot_create():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"customers": {"view": True, "manage": False}}),
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"customers": {"view": True, "manage": False}}),
        ],
        fetch_results=[[client_row(client_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    list_response = client.get(
        "/api/v1/client-hub/clients",
        headers={"X-Workspace-Id": str(workspace_id)},
    )
    create_response = client.post(
        "/api/v1/client-hub/clients",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Royal Hotel"},
    )

    clear_overrides()
    assert list_response.status_code == 200
    assert create_response.status_code == 403


def test_staff_with_payments_view_can_view_summary_but_cannot_create():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(
                {"payments_bills": {"view": True, "manage": False}},
            ),
            {
                "today_collection": Decimal("100.00"),
                "today_expenses": Decimal("0.00"),
                "pending_from_customers": Decimal("0.00"),
                "supplier_dues": Decimal("0.00"),
                "month_collection": Decimal("100.00"),
            },
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(
                {"payments_bills": {"view": True, "manage": False}},
            ),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    summary_response = client.get(
        "/api/v1/money/summary",
        headers={"X-Workspace-Id": str(workspace_id)},
    )
    create_response = client.post(
        "/api/v1/money/transactions",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "type": "income",
            "status": "paid",
            "amount": "100.00",
            "payment_method": "cash",
            "transaction_date": "2026-07-04",
        },
    )

    clear_overrides()
    assert summary_response.status_code == 200
    assert create_response.status_code == 403


def test_staff_with_products_view_can_list_but_cannot_create():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(
                {"products_stock": {"view": True, "manage": False}},
            ),
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(
                {"products_stock": {"view": True, "manage": False}},
            ),
        ],
        fetch_results=[[product_row(product_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    list_response = client.get(
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(workspace_id)},
    )
    create_response = client.post(
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Fresh Chicken", "slug": "fresh-chicken"},
    )

    clear_overrides()
    assert list_response.status_code == 200
    assert create_response.status_code == 403


def test_staff_with_documents_view_can_list_but_cannot_delete():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"documents": {"view": True, "manage": False}}),
            {"documents_setup_completed_at": datetime(2026, 7, 4, tzinfo=timezone.utc)},
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"documents": {"view": True, "manage": False}}),
        ],
        fetch_results=[[document_row(document_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    list_response = client.get(
        "/api/v1/documents",
        headers={"X-Workspace-Id": str(workspace_id)},
    )
    delete_response = client.delete(
        f"/api/v1/documents/{document_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert list_response.status_code == 200
    assert delete_response.status_code == 403


def test_staff_without_staff_manage_cannot_create_staff():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(
                {"staff_management": {"view": True, "manage": False}},
            ),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/members",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Cashier"},
    )

    clear_overrides()
    assert response.status_code == 403


def test_staff_without_ask_ai_view_cannot_chat():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"ask_ai": {"view": False, "manage": False}}),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"message": "Tell me about my business"},
    )

    clear_overrides()
    assert response.status_code == 403


def test_staff_without_ai_studio_manage_cannot_generate():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"ai_studio": {"view": True, "manage": False}}),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create a WhatsApp ad"},
    )

    clear_overrides()
    assert response.status_code == 403
