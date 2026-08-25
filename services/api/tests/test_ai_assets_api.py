from datetime import datetime, timezone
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


def install_overrides(connection, auth_user_id):
    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection


def verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id):
    return [
        {"id": profile_id, "auth_user_id": auth_user_id},
        {
            "id": membership_id,
            "workspace_id": workspace_id,
            "user_profile_id": profile_id,
        },
    ]


def asset_row(asset_id, workspace_id, profile_id, **overrides):
    now = datetime(2026, 7, 2, tzinfo=timezone.utc)
    row = {
        "id": asset_id,
        "workspace_id": workspace_id,
        "created_by": profile_id,
        "source_asset_id": None,
        "source_generation_id": "studio-1",
        "asset_type": "image",
        "name": "Fresh chicken poster",
        "prompt": "Create a premium fresh chicken poster.",
        "content_text": None,
        "description": "Poster prompt fallback.",
        "folder": "Marketing",
        "tags": ["poster", "chicken"],
        "is_favorite": False,
        "status": "active",
        "engine": "image",
        "provider": "central-ai",
        "model": "gpt-image-2",
        "platform": "Instagram",
        "aspect_ratio": "4:5",
        "duration_seconds": None,
        "size_bytes": None,
        "mime_type": None,
        "media_url": None,
        "preview_url": None,
        "download_url": None,
        "storage_bucket": None,
        "storage_path": None,
        "generation_time_seconds": None,
        "metadata": {"safe": True},
        "created_at": now,
        "updated_at": now,
        "archived_at": None,
        "restored_at": None,
        "deleted_at": None,
    }
    row.update(overrides)
    return row


def test_ai_assets_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/ai/assets")

    assert response.status_code == 401


def test_ai_assets_list_is_workspace_scoped_and_filterable():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    asset_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=verified_context_connection(
            workspace_id,
            profile_id,
            auth_user_id,
            membership_id,
        ),
        fetch_results=[[asset_row(asset_id, workspace_id, profile_id)]],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/ai/assets?type=image&search=poster&favorite=false&folder=Marketing&tag=poster&date_filter=week&sort=az",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["assets"][0]["id"] == str(asset_id)
    query, args = connection.calls[2]
    assert "from ai_assets" in query.lower()
    assert "workspace_id = $1" in query.lower()
    assert "deleted_at is null" in query.lower()
    assert args[:8] == (
        workspace_id,
        "image",
        "active",
        False,
        "Marketing",
        "poster",
        "poster",
        "week",
    )


def test_ai_asset_create_discards_fake_media_urls():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    asset_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            asset_row(asset_id, workspace_id, profile_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/assets",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "asset_type": "image",
            "name": "Poster",
            "prompt": "Prompt",
            "media_url": "data:image/png;base64,abc",
            "preview_url": "file:///tmp/fake.png",
            "download_url": "https://cdn.example.com/poster.png",
        },
    )

    clear_overrides()
    assert response.status_code == 200
    insert_query, insert_args = connection.calls[2]
    assert "insert into ai_assets" in insert_query.lower()
    assert insert_args[0] == workspace_id
    assert insert_args[1] == profile_id
    assert insert_args[20] is None
    assert insert_args[21] is None
    assert insert_args[22] == "https://cdn.example.com/poster.png"


def test_ai_asset_update_archive_restore_delete_and_duplicate_are_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    asset_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            asset_row(asset_id, workspace_id, profile_id, name="Renamed"),
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            asset_row(asset_id, workspace_id, profile_id, status="archived"),
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            asset_row(asset_id, workspace_id, profile_id),
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            asset_row(asset_id, workspace_id, profile_id, status="deleted"),
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            asset_row(uuid4(), workspace_id, profile_id, source_asset_id=asset_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    responses = [
        client.patch(
            f"/api/v1/ai/assets/{asset_id}",
            headers={"X-Workspace-Id": str(workspace_id)},
            json={"name": "Renamed", "is_favorite": True},
        ),
        client.patch(
            f"/api/v1/ai/assets/{asset_id}/archive",
            headers={"X-Workspace-Id": str(workspace_id)},
        ),
        client.patch(
            f"/api/v1/ai/assets/{asset_id}/restore",
            headers={"X-Workspace-Id": str(workspace_id)},
        ),
        client.delete(
            f"/api/v1/ai/assets/{asset_id}",
            headers={"X-Workspace-Id": str(workspace_id)},
        ),
        client.post(
            f"/api/v1/ai/assets/{asset_id}/duplicate",
            headers={"X-Workspace-Id": str(workspace_id)},
        ),
    ]

    clear_overrides()
    assert [response.status_code for response in responses] == [200, 200, 200, 200, 200]
    assert "update ai_assets" in connection.calls[2][0].lower()
    assert connection.calls[2][1][1] == workspace_id
    assert "status = $3" in connection.calls[5][0].lower()
    assert connection.calls[5][1] == (asset_id, workspace_id, "archived")
    assert "deleted_at = null" in connection.calls[8][0].lower()
    assert "status = $3" in connection.calls[11][0].lower()
    assert connection.calls[11][1] == (asset_id, workspace_id, "deleted")
    assert "insert into ai_assets" in connection.calls[14][0].lower()
    assert connection.calls[14][1] == (asset_id, workspace_id, profile_id)
