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


def client_row(client_id):
    return {
        "id": client_id,
        "name": "Amina Khan",
        "type": "lead",
        "phone": "+92 300 0000000",
        "email": "amina@example.com",
        "company": "Amina Studio",
        "status": "active",
        "follow_up_status": "needed",
        "notes": "Interested in product catalog setup.",
    }


def test_client_hub_clients_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/client-hub/clients")

    assert response.status_code == 401


def test_client_hub_clients_list_is_workspace_scoped_and_filterable():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=verified_context_connection(
            workspace_id,
            profile_id,
            auth_user_id,
            membership_id,
        ),
        fetch_results=[[client_row(client_id)]],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/client-hub/clients?type=lead&status=active&search=Amina",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["clients"][0]["id"] == str(client_id)
    query, args = connection.calls[2]
    query = query.lower()
    assert "from client_hub_clients" in query
    assert "workspace_id = $1" in query
    assert "deleted_at is null" in query
    assert "archived_at is null" in query
    assert args == (workspace_id, "active", "lead", "Amina")
    forbidden = {"workspace_id", "created_by", "deleted_at", "archived_at", "secret"}
    assert forbidden.isdisjoint(str(body).lower())


def test_client_hub_client_create_uses_verified_workspace_and_profile():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            client_row(client_id),
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/client-hub/clients",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Amina Khan",
            "type": "lead",
            "phone": "+92 300 0000000",
            "email": "amina@example.com",
            "company": "Amina Studio",
            "status": "active",
            "follow_up_status": "needed",
            "notes": "Interested in product catalog setup.",
        },
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["id"] == str(client_id)
    insert_query, insert_args = connection.calls[2]
    assert "insert into client_hub_clients" in insert_query.lower()
    assert insert_args[0] == workspace_id
    assert insert_args[1] == profile_id


def test_client_hub_client_create_requires_name():
    clear_overrides()
    auth_user_id = uuid4()
    connection = FakeConnection()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app, raise_server_exceptions=False)

    response = client.post("/api/v1/client-hub/clients", json={"name": ""})

    clear_overrides()
    assert response.status_code == 422


def test_client_hub_client_update_is_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            client_row(client_id),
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
        f"/api/v1/client-hub/clients/{client_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"phone": "+92 301 1111111", "follow_up_status": "scheduled"},
    )

    clear_overrides()
    assert response.status_code == 200
    update_query, update_args = connection.calls[2]
    query = update_query.lower()
    assert "update client_hub_clients" in query
    assert "workspace_id = $2" in query
    assert "deleted_at is null" in query
    assert update_args[0] == client_id
    assert update_args[1] == workspace_id


def test_client_hub_client_delete_archives_workspace_client():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
    row = client_row(client_id)
    row["status"] = "archived"
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            row,
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.delete(
        f"/api/v1/client-hub/clients/{client_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    delete_query, delete_args = connection.calls[2]
    query = delete_query.lower()
    assert "update client_hub_clients" in query
    assert "archived_at = now()" in query
    assert "deleted_at = now()" in query
    assert "workspace_id = $2" in query
    assert delete_args == (client_id, workspace_id)


def test_client_hub_cross_workspace_update_blocked():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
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

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.patch(
        f"/api/v1/client-hub/clients/{client_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"status": "qualified"},
    )

    clear_overrides()
    assert response.status_code == 404
    update_query, update_args = connection.calls[2]
    assert "workspace_id = $2" in update_query.lower()
    assert update_args[0] == client_id
    assert update_args[1] == workspace_id


def test_client_hub_cross_workspace_delete_blocked():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    client_id = uuid4()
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

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.delete(
        f"/api/v1/client-hub/clients/{client_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 404
    delete_query, delete_args = connection.calls[2]
    assert "workspace_id = $2" in delete_query.lower()
    assert delete_args == (client_id, workspace_id)

