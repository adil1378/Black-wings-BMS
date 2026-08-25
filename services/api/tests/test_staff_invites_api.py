import hashlib
from datetime import datetime, timedelta, timezone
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


def staff_row(member_id):
    now = datetime(2026, 7, 5, tzinfo=timezone.utc)
    return {
        "id": member_id,
        "name": "Cashier One",
        "email": "cashier@example.com",
        "phone": "9999999999",
        "role": "cashier",
        "status": "invited",
        "permissions": {"payments_bills": {"view": True, "manage": True}},
        "created_at": now,
        "updated_at": now,
        "archived_at": None,
    }


def invite_row(
    invite_id,
    staff_member_id,
    *,
    status="pending",
    workspace_id=None,
    expires_at=None,
):
    now = datetime(2026, 7, 5, tzinfo=timezone.utc)
    return {
        "id": invite_id,
        "workspace_id": workspace_id or uuid4(),
        "staff_member_id": staff_member_id,
        "email": "cashier@example.com",
        "phone": "9999999999",
        "status": status,
        "expires_at": expires_at or now,
        "created_at": now,
        "updated_at": now,
        "cancelled_at": now if status == "cancelled" else None,
        "last_sent_at": now,
    }


def invite_accept_row(
    invite_id,
    staff_member_id,
    workspace_id,
    *,
    status="pending",
    expires_at=None,
):
    row = invite_row(
        invite_id,
        staff_member_id,
        status=status,
        workspace_id=workspace_id,
        expires_at=expires_at or datetime.now(timezone.utc) + timedelta(days=1),
    )
    row.update(
        {
            "staff_member_name": "Cashier One",
            "role": "cashier",
            "permissions": {"payments_bills": {"view": True, "manage": True}},
        },
    )
    return row


def accepted_row(staff_member_id, workspace_id):
    return {
        "staff_member_id": staff_member_id,
        "workspace_id": workspace_id,
        "role": "cashier",
        "permissions": {"payments_bills": {"view": True, "manage": True}},
        "status": "active",
    }


def token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def test_owner_can_create_invite_and_receives_raw_token_once():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            None,
            staff_row(staff_member_id),
            invite_row(invite_id, staff_member_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/invites",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Cashier One",
            "email": "Cashier@Example.com",
            "phone": "9999999999",
            "role": "cashier",
            "permissions": {"payments_bills": {"view": True, "manage": True}},
        },
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(invite_id)
    assert body["staff_member_id"] == str(staff_member_id)
    assert body["invite_token"]
    assert body["invite_token"] in body["invite_link"]
    assert "invite_token_hash" not in body
    invite_insert_query, invite_insert_args = connection.calls[4]
    assert "insert into business_staff_invites" in invite_insert_query.lower()
    assert invite_insert_args[4] != body["invite_token"]
    assert len(invite_insert_args[4]) == 64


def test_list_invites_never_returns_token_material():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            None,
        ],
        fetch_results=[[invite_row(invite_id, staff_member_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/staff/invites",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    invite = response.json()["invites"][0]
    assert invite["id"] == str(invite_id)
    assert "invite_token" not in invite
    assert "invite_token_hash" not in invite
    assert "invite_link" not in invite


def test_owner_can_cancel_pending_invite():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            None,
            invite_row(invite_id, staff_member_id),
            invite_row(invite_id, staff_member_id, status="cancelled"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        f"/api/v1/staff/invites/{invite_id}/cancel",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    cancel_query, cancel_args = connection.calls[4]
    assert "status = 'cancelled'" in cancel_query.lower()
    assert cancel_args == (invite_id, workspace_id)


def test_owner_can_resend_pending_invite_and_gets_new_token():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            None,
            invite_row(invite_id, staff_member_id),
            invite_row(invite_id, staff_member_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        f"/api/v1/staff/invites/{invite_id}/resend",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["invite_token"]
    assert body["invite_token"] in body["invite_link"]
    assert "invite_token_hash" not in body
    resend_query, resend_args = connection.calls[4]
    assert "last_sent_at = now()" in resend_query.lower()
    assert resend_args[0] == invite_id
    assert resend_args[1] == workspace_id
    assert resend_args[2] != body["invite_token"]
    assert len(resend_args[2]) == 64


def test_cancelled_invite_cannot_be_resent():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            None,
            invite_row(invite_id, staff_member_id, status="cancelled"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        f"/api/v1/staff/invites/{invite_id}/resend",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 403


def test_staff_without_manage_cannot_create_cancel_or_resend_invite():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    readonly_permissions = {"staff_management": {"view": True, "manage": False}}
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(readonly_permissions),
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(readonly_permissions),
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row(readonly_permissions),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    create_response = client.post(
        "/api/v1/staff/invites",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Cashier One", "email": "cashier@example.com"},
    )
    cancel_response = client.post(
        f"/api/v1/staff/invites/{invite_id}/cancel",
        headers={"X-Workspace-Id": str(workspace_id)},
    )
    resend_response = client.post(
        f"/api/v1/staff/invites/{invite_id}/resend",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert create_response.status_code == 403
    assert cancel_response.status_code == 403
    assert resend_response.status_code == 403


def test_validate_pending_invite_token_returns_safe_preview():
    clear_overrides()
    auth_user_id = uuid4()
    workspace_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    raw_token = "preview-token"
    connection = FakeConnection(
        fetchrow_results=[
            invite_accept_row(invite_id, staff_member_id, workspace_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/staff/invites/accept",
        params={"token": raw_token},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace_id"] == str(workspace_id)
    assert body["staff_member_name"] == "Cashier One"
    assert body["role"] == "cashier"
    assert body["email"] == "cashier@example.com"
    assert "invite_token" not in body
    assert "invite_token_hash" not in body
    lookup_query, lookup_args = connection.calls[0]
    assert "invite_token_hash = $1" in lookup_query
    assert lookup_args == (token_hash(raw_token),)


def test_validate_invalid_invite_token_rejected():
    clear_overrides()
    auth_user_id = uuid4()
    connection = FakeConnection(fetchrow_results=[None])
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/staff/invites/accept",
        params={"token": "missing-token"},
    )

    clear_overrides()
    assert response.status_code == 400


def test_validate_expired_cancelled_and_accepted_invites_rejected():
    for invite_status, expires_at in (
        ("pending", datetime.now(timezone.utc) - timedelta(days=1)),
        ("expired", None),
        ("cancelled", None),
        ("accepted", None),
    ):
        clear_overrides()
        auth_user_id = uuid4()
        workspace_id = uuid4()
        staff_member_id = uuid4()
        invite_id = uuid4()
        connection = FakeConnection(
            fetchrow_results=[
                invite_accept_row(
                    invite_id,
                    staff_member_id,
                    workspace_id,
                    status=invite_status,
                    expires_at=expires_at,
                ),
            ],
        )
        install_overrides(connection, auth_user_id)
        client = TestClient(app)

        response = client.get(
            "/api/v1/staff/invites/accept",
            params={"token": f"{invite_status}-token"},
        )

        clear_overrides()
        assert response.status_code == 400


def test_authenticated_user_can_accept_pending_invite():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    raw_token = "accept-token"
    connection = FakeConnection(
        fetchrow_results=[
            invite_accept_row(invite_id, staff_member_id, workspace_id),
            {"id": profile_id, "auth_user_id": auth_user_id},
            accepted_row(staff_member_id, workspace_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/invites/accept",
        json={"token": raw_token},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace_id"] == str(workspace_id)
    assert body["staff_member_id"] == str(staff_member_id)
    assert body["role"] == "cashier"
    assert body["status"] == "active"
    assert body["permissions"]["payments_bills"] == {"view": True, "manage": True}
    assert "invite_token" not in body
    assert "invite_token_hash" not in body
    accept_query, accept_args = connection.calls[2]
    assert "status = 'accepted'" in accept_query.lower()
    assert "set user_profile_id = $2" in accept_query.lower()
    assert accept_args == (token_hash(raw_token), profile_id)


def test_accept_invite_creates_active_workspace_membership_if_missing():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            invite_accept_row(invite_id, staff_member_id, workspace_id),
            {"id": profile_id, "auth_user_id": auth_user_id},
            accepted_row(staff_member_id, workspace_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/invites/accept",
        json={"token": "membership-create-token"},
    )

    clear_overrides()
    assert response.status_code == 200
    accept_query, accept_args = connection.calls[2]
    normalized_query = accept_query.lower()
    assert "insert into workspace_memberships" in normalized_query
    assert "select workspace_id, $2, 'active'" in normalized_query
    assert accept_args == (token_hash("membership-create-token"), profile_id)


def test_accept_invite_reactivates_existing_workspace_membership():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            invite_accept_row(invite_id, staff_member_id, workspace_id),
            {"id": profile_id, "auth_user_id": auth_user_id},
            accepted_row(staff_member_id, workspace_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/invites/accept",
        json={"token": "membership-reactivate-token"},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    accept_query, _ = connection.calls[2]
    normalized_query = accept_query.lower()
    assert "update workspace_memberships" in normalized_query
    assert "set status = 'active'" in normalized_query
    assert "deleted_at = null" in normalized_query
    assert body["permissions"]["payments_bills"] == {"view": True, "manage": True}


def test_accepted_invite_token_cannot_be_accepted_twice():
    clear_overrides()
    auth_user_id = uuid4()
    workspace_id = uuid4()
    staff_member_id = uuid4()
    invite_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            invite_accept_row(
                invite_id,
                staff_member_id,
                workspace_id,
                status="accepted",
            ),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/staff/invites/accept",
        json={"token": "already-used-token"},
    )

    clear_overrides()
    assert response.status_code == 400
    assert len(connection.calls) == 1
