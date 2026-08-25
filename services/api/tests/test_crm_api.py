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


def test_crm_foundation_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/crm/foundation")

    assert response.status_code == 401


def test_crm_foundation_returns_safe_empty_contract_for_verified_workspace():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/crm/foundation",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {"id": str(workspace_id)},
        "module": "crm",
        "status": "foundation",
        "contacts": {"status": "empty", "items": []},
        "leads": {"status": "empty", "items": []},
        "activity": {"status": "empty", "items": []},
    }
    assert "from user_profiles" in connection.calls[0][0]
    assert "from workspace_memberships" in connection.calls[1][0]
    forbidden_keys = {
        "token",
        "cookie",
        "authorization",
        "jwt",
        "secret",
        "membership_id",
        "membership_status",
        "permissions",
        "role_permissions",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_crm_foundation_rejects_unauthorized_workspace_hint_safely():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    requested_workspace_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection(
            fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        )

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/crm/foundation",
        headers={"X-Workspace-Id": str(requested_workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 403
    assert response.json() == {"detail": "Active workspace membership was not found."}
    forbidden_values = {
        "token",
        "cookie",
        "authorization",
        "jwt",
        "secret",
        "postgres",
        "supabase_service_role_key",
    }
    assert forbidden_values.isdisjoint(str(response.json()).lower())


def test_crm_foundation_uses_current_workspace_resolution_without_hint():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        fetch_results=[
            [
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/crm/foundation")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["contacts"] == {"status": "empty", "items": []}
    assert connection.calls[1][1] == (profile_id,)


def test_crm_foundation_uses_preferred_workspace_without_hint():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        fetch_results=[
            [
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/crm/foundation")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["workspace"] == {"id": str(workspace_id)}
