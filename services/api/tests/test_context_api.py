from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.core.request_context import RequestContext, UserProfileContext
from app.dependencies.auth import get_auth_context
from app.dependencies.context import get_request_context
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


def test_me_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/me")

    assert response.status_code == 401


def test_me_returns_safe_response_with_mocked_context():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()

    async def override_context():
        return RequestContext(
            auth=AuthContext(auth_user_id=auth_user_id),
            user_profile=UserProfileContext(id=profile_id, auth_user_id=auth_user_id),
        )

    app.dependency_overrides[get_request_context] = override_context
    client = TestClient(app)

    response = client.get("/api/v1/me")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "auth": {
            "authenticated": True,
            "auth_user_id": str(auth_user_id),
        },
        "profile": {
            "id": str(profile_id),
            "status": "active",
        },
    }
    forbidden_keys = {"token", "secret", "permissions", "role_permissions"}
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_me_resolves_profile_from_authenticated_identity():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/me")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "auth": {
            "authenticated": True,
            "auth_user_id": str(auth_user_id),
        },
        "profile": {
            "id": str(profile_id),
            "status": "active",
        },
    }
    assert connection.calls[0][1] == (auth_user_id,)
    assert "from user_profiles" in connection.calls[0][0]
    assert "auth_user_id = $1" in connection.calls[0][0]
    assert "status = 'active'" in connection.calls[0][0]
    assert "deleted_at is null" in connection.calls[0][0]
    forbidden_keys = {
        "token",
        "cookie",
        "authorization",
        "jwt",
        "secret",
        "permissions",
        "role_permissions",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_me_with_missing_profile_returns_safe_profile_missing_error():
    clear_overrides()
    auth_user_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection()

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/me")

    clear_overrides()
    assert response.status_code == 403
    assert response.json() == {"detail": "Active user profile was not found."}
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


def test_current_workspace_without_membership_bootstraps_default_workspace():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection(
            fetchrow_results=[
                {"id": profile_id, "auth_user_id": auth_user_id},
                {
                    "id": workspace_id,
                    "name": "Black Wings Workspace",
                    "slug": "workspace",
                },
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
                {
                    "name": "Black Wings Workspace",
                    "business_type": None,
                    "industry": None,
                    "team_size": None,
                    "location": None,
                },
            ],
            fetch_results=[[]],
        )

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/workspaces/current")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {
            "id": str(workspace_id),
            "membership_id": str(membership_id),
            "membership_status": "active",
        },
        "setup": {
            "name": "Black Wings Workspace",
            "business_type": None,
            "industry": None,
            "team_size": None,
            "location": None,
            "documents_setup_complete": False,
        },
    }
    forbidden_values = {"token", "cookie", "authorization", "jwt", "secret"}
    assert forbidden_values.isdisjoint(str(body).lower())



def test_current_workspace_resolves_active_membership_without_frontend_hint():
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
    connection.fetchrow_results.append(
        {
            "name": "Alpha Studio",
            "business_type": "service",
            "industry": "Operations",
            "team_size": "1-5",
            "location": "Remote",
        },
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/workspaces/current")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {
            "id": str(workspace_id),
            "membership_id": str(membership_id),
            "membership_status": "active",
        },
        "setup": {
            "name": "Alpha Studio",
            "business_type": "service",
            "industry": "Operations",
            "team_size": "1-5",
            "location": "Remote",
            "documents_setup_complete": False,
        },
    }
    assert connection.calls[1][1] == (profile_id,)
    assert "from workspace_memberships" in connection.calls[1][0]
    assert "wm.user_profile_id = $1" in connection.calls[1][0]
    assert "wm.status = 'active'" in connection.calls[1][0]
    assert "wm.deleted_at is null" in connection.calls[1][0]
    assert "bw.status = 'active'" in connection.calls[1][0]
    assert "bw.deleted_at is null" in connection.calls[1][0]
    assert "limit 1" in connection.calls[1][0]
    forbidden_keys = {
        "token",
        "cookie",
        "authorization",
        "jwt",
        "secret",
        "permissions",
        "role_permissions",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())

def test_current_workspace_rejects_invalid_workspace_header():
    clear_overrides()
    auth_user_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    app.dependency_overrides[get_auth_context] = override_auth
    client = TestClient(app)

    response = client.get(
        "/api/v1/workspaces/current",
        headers={"X-Workspace-Id": "not-a-uuid"},
    )

    clear_overrides()
    assert response.status_code == 400
    assert response.json()["detail"] == "X-Workspace-Id header must be a valid UUID."


def test_current_workspace_rejects_unauthorized_requested_workspace():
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
        "/api/v1/workspaces/current",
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


def test_current_workspace_prefers_completed_active_workspace_when_no_hint():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    completed_workspace_id = uuid4()
    completed_membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        fetch_results=[
            [
                {
                    "id": completed_membership_id,
                    "workspace_id": completed_workspace_id,
                    "user_profile_id": profile_id,
                },
            ],
        ],
    )
    connection.fetchrow_results.append(
        {
            "name": "Completed Studio",
            "business_type": "service",
            "industry": "Operations",
            "team_size": "1-5",
            "location": "Remote",
        },
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/workspaces/current")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {
            "id": str(completed_workspace_id),
            "membership_id": str(completed_membership_id),
            "membership_status": "active",
        },
        "setup": {
            "name": "Completed Studio",
            "business_type": "service",
            "industry": "Operations",
            "team_size": "1-5",
            "location": "Remote",
            "documents_setup_complete": False,
        },
    }
    assert connection.calls[1][1] == (profile_id,)
    assert "business_type" in connection.calls[1][0]
    assert "wm.created_at desc" in connection.calls[1][0]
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


def test_current_workspace_returns_safe_response_with_verified_context():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection(
            fetchrow_results=[
                {"id": profile_id, "auth_user_id": auth_user_id},
                {
                    "id": membership_id,
                    "workspace_id": workspace_id,
                    "user_profile_id": profile_id,
                },
                {
                    "name": "Alpha Studio",
                    "business_type": None,
                    "industry": None,
                    "team_size": None,
                    "location": None,
                },
            ],
        )

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/workspaces/current",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {
            "id": str(workspace_id),
            "membership_id": str(membership_id),
            "membership_status": "active",
        },
        "setup": {
            "name": "Alpha Studio",
            "business_type": None,
            "industry": None,
            "team_size": None,
            "location": None,
            "documents_setup_complete": False,
        },
    }
    forbidden_keys = {"token", "secret", "permissions", "role_permissions"}
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_workspace_list_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/workspaces")

    assert response.status_code == 401


def test_workspace_list_bootstraps_default_workspace_for_profile_without_memberships():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": workspace_id,
                "name": "Black Wings Workspace",
                "slug": "workspace",
            },
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
        fetch_results=[
            [],
            [
                {
                    "id": workspace_id,
                    "name": "Black Wings Workspace",
                    "slug": "workspace",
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

    response = client.get("/api/v1/workspaces")

    clear_overrides()
    assert response.status_code == 200
    assert response.json() == {
        "workspaces": [
            {
                "id": str(workspace_id),
                "name": "Black Wings Workspace",
                "slug": "workspace",
            },
        ],
    }
    assert connection.calls[0][1] == (auth_user_id,)
    assert connection.calls[1][1] == (profile_id,)
    assert "insert into business_workspaces" in connection.calls[2][0]
    assert "insert into workspace_memberships" in connection.calls[3][0]
    assert not any("membership_roles" in call[0] for call in connection.calls)


def test_workspace_list_returns_only_safe_authorized_workspace_summaries():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    first_workspace_id = uuid4()
    second_workspace_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[{"id": profile_id, "auth_user_id": auth_user_id}],
        fetch_results=[
            [
                {
                    "id": first_workspace_id,
                    "name": "Alpha Studio",
                    "slug": "alpha-studio",
                },
                {
                    "id": second_workspace_id,
                    "name": "Beta Labs",
                    "slug": "beta-labs",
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

    response = client.get("/api/v1/workspaces")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspaces": [
            {
                "id": str(first_workspace_id),
                "name": "Alpha Studio",
                "slug": "alpha-studio",
            },
            {
                "id": str(second_workspace_id),
                "name": "Beta Labs",
                "slug": "beta-labs",
            },
        ],
    }
    query = connection.calls[1][0]
    assert "from workspace_memberships" in query
    assert "join business_workspaces" in query
    assert "wm.user_profile_id = $1" in query
    assert "wm.status = 'active'" in query
    assert "wm.deleted_at is null" in query
    assert "bw.status = 'active'" in query
    assert "bw.deleted_at is null" in query
    assert "order by bw.name asc, bw.id asc" in query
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


def test_workspace_list_with_missing_profile_returns_safe_profile_missing_error():
    clear_overrides()
    auth_user_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection()

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get("/api/v1/workspaces")

    clear_overrides()
    assert response.status_code == 403
    assert response.json() == {"detail": "Active user profile was not found."}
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


def test_workspace_setup_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.patch(
        "/api/v1/workspaces/current/setup",
        json={"name": "Black Wings Studio"},
    )

    assert response.status_code == 401


def test_workspace_setup_updates_only_backend_verified_workspace():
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
            {
                "name": "Black Wings Studio",
                "business_type": "service",
                "industry": "Operations",
                "team_size": "1-5",
                "location": "Remote",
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

    response = client.patch(
        "/api/v1/workspaces/current/setup",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Black Wings Studio",
            "business_type": "service",
            "industry": "Operations",
            "team_size": "1-5",
            "location": "Remote",
        },
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {
            "name": "Black Wings Studio",
            "business_type": "service",
            "industry": "Operations",
            "team_size": "1-5",
            "location": "Remote",
            "documents_setup_complete": False,
        },
    }
    update_query, update_args = connection.calls[2]
    query = update_query.lower()
    assert "update business_workspaces" in query
    assert "where id = $1" in query
    assert "status = 'active'" in query
    assert "deleted_at is null" in query
    assert update_args == (
        workspace_id,
        "Black Wings Studio",
        "service",
        "Operations",
        "1-5",
        "Remote",
    )
    forbidden_keys = {
        "token",
        "cookie",
        "authorization",
        "jwt",
        "secret",
        "membership_id",
        "permissions",
        "role_permissions",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_workspace_setup_rejects_unauthorized_workspace_hint_safely():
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

    response = client.patch(
        "/api/v1/workspaces/current/setup",
        headers={"X-Workspace-Id": str(requested_workspace_id)},
        json={"name": "Blocked Workspace"},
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

