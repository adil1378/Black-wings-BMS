from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app
from app.services.permissions import full_permissions


class FakeConnection:
    def __init__(self, fetchrow_results=None, fetch_results=None, fetchval_results=None):
        self.fetchrow_results = list(fetchrow_results or [])
        self.fetch_results = list(fetch_results or [])
        self.fetchval_results = list(fetchval_results or [])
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

    async def fetchval(self, query, *args):
        self.calls.append((query, args))
        if not self.fetchval_results:
            return 0
        return self.fetchval_results.pop(0)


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


def install_overrides(connection, auth_user_id):
    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection


def staff_row(
    member_id,
    *,
    role="staff",
    status="active",
    user_profile_id=None,
    permissions=None,
):
    now = datetime(2026, 7, 2, tzinfo=timezone.utc)
    return {
        "id": member_id,
        "workspace_id": uuid4(),
        "user_profile_id": user_profile_id,
        "name": "Amina Staff",
        "email": "amina@example.com",
        "phone": "+919999999999",
        "role": role,
        "status": status,
        "permissions": permissions or {
            "payments_bills": {"view": True, "manage": True}
        },
        "created_at": now,
        "updated_at": now,
        "archived_at": None if status != "archived" else now,
    }


def test_staff_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/staff/members")

    assert response.status_code == 401


def test_permissions_current_defaults_owner_to_full_access():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=verified_context_connection(
            workspace_id,
            profile_id,
            auth_user_id,
            membership_id,
        )
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/staff/permissions/current",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "owner"
    assert body["source"] == "workspace_owner_default"
    assert body["permissions"]["staff_management"]["manage"] is True
    assert body["permissions"]["settings"]["manage"] is True


def test_owner_can_list_staff():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    member_id = uuid4()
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
        fetch_results=[[staff_row(member_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/staff/members",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["members"][0]["id"] == str(member_id)
    list_query, list_args = connection.calls[3]
    assert "from business_staff_members" in list_query.lower()
    assert list_args == (workspace_id,)


def test_owner_can_create_staff_member_with_permissions():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    member_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            None,
            staff_row(member_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/members",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Cashier One",
            "email": "cashier@example.com",
            "phone": "9999999999",
            "role": "cashier",
            "status": "active",
            "permissions": {"payments_bills": {"view": True, "manage": True}},
        },
    )

    clear_overrides()
    assert response.status_code == 200
    insert_query, insert_args = connection.calls[3]
    assert "insert into business_staff_members" in insert_query.lower()
    assert insert_args[0] == workspace_id
    assert insert_args[7] == profile_id


def test_owner_can_update_staff_permissions():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    member_id = uuid4()
    existing = staff_row(member_id)
    updated = staff_row(
        member_id,
        permissions={"customers": {"view": True, "manage": False}},
    )
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            None,
            existing,
            updated,
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        f"/api/v1/staff/members/{member_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "permissions": {"customers": {"view": True, "manage": False}},
        },
    )

    clear_overrides()
    assert response.status_code == 200
    update_query, update_args = connection.calls[4]
    assert "update business_staff_members" in update_query.lower()
    assert update_args[0] == member_id
    assert update_args[1] == workspace_id


def test_owner_can_archive_staff_member():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    member_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            None,
            staff_row(member_id),
            staff_row(member_id, status="archived"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.delete(
        f"/api/v1/staff/members/{member_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    archive_query, archive_args = connection.calls[4]
    assert "status = 'archived'" in archive_query.lower()
    assert archive_args == (member_id, workspace_id)


def test_owner_cannot_archive_themselves():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    member_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            None,
            staff_row(
                member_id,
                role="owner",
                user_profile_id=profile_id,
                permissions=full_permissions(),
            ),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.delete(
        f"/api/v1/staff/members/{member_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 403
    assert "archive yourself" in response.json()["detail"]


def test_staff_without_manage_permission_cannot_manage_staff():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    member_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            staff_row(member_id, user_profile_id=profile_id, permissions={}),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/staff/members",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 403


def test_invalid_role_rejected():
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
            None,
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/members",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Bad Role", "role": "admin"},
    )

    clear_overrides()
    assert response.status_code == 422


def test_invalid_permission_key_rejected():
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
            None,
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/members",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Bad Permission",
            "permissions": {"unknown_module": {"view": True}},
        },
    )

    clear_overrides()
    assert response.status_code == 422
    assert "Invalid permission area" in response.json()["detail"]
