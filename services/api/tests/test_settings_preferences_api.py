from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app


class FakeConnection:
    def __init__(self, fetchrow_results=None):
        self.fetchrow_results = list(fetchrow_results or [])
        self.calls = []
        self.enforce_staff_permissions = True

    async def fetchrow(self, query, *args):
        self.calls.append((query, args))
        if not self.fetchrow_results:
            return None
        return self.fetchrow_results.pop(0)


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


def user_preferences_row(
    language="english",
    theme="dark",
    date_format="dd_mmm_yyyy",
    default_dashboard_view="overview",
):
    return {
        "language": language,
        "theme": theme,
        "date_format": date_format,
        "default_dashboard_view": default_dashboard_view,
    }


def workspace_preferences_row(currency="INR"):
    return {"currency": currency}


def staff_permission_row(permissions):
    return {
        "role": "staff",
        "status": "active",
        "permissions": permissions,
    }


def owner_permission_row():
    return {
        "role": "owner",
        "status": "active",
        "permissions": {},
    }


def test_get_preferences_returns_defaults_when_no_rows_exist():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(),
            workspace_preferences_row(),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json() == {
        "user": {
            "language": "english",
            "theme": "dark",
            "date_format": "dd_mmm_yyyy",
            "default_dashboard_view": "overview",
        },
        "workspace": {"currency": "INR"},
    }


def test_get_preferences_returns_saved_rows():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(
                language="hinglish",
                date_format="yyyy_mm_dd",
                default_dashboard_view="reports",
            ),
            workspace_preferences_row("USD"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["user"]["language"] == "hinglish"
    assert response.json()["user"]["date_format"] == "yyyy_mm_dd"
    assert response.json()["user"]["default_dashboard_view"] == "reports"
    assert response.json()["workspace"]["currency"] == "USD"


def test_patch_user_preferences_updates_user_fields():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(
                language="hinglish",
                date_format="dd_mm_yyyy",
                default_dashboard_view="modules",
            ),
            workspace_preferences_row(),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "user": {
                "language": "hinglish",
                "theme": "dark",
                "date_format": "dd_mm_yyyy",
                "default_dashboard_view": "modules",
            },
        },
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["user"] == {
        "language": "hinglish",
        "theme": "dark",
        "date_format": "dd_mm_yyyy",
        "default_dashboard_view": "modules",
    }


def test_patch_language_accepts_english_and_hinglish():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(language="english"),
            workspace_preferences_row(),
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(language="hinglish"),
            workspace_preferences_row(),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    english_response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"user": {"language": "english"}},
    )
    hinglish_response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"user": {"language": "hinglish"}},
    )

    clear_overrides()
    assert english_response.status_code == 200
    assert hinglish_response.status_code == 200
    assert english_response.json()["user"]["language"] == "english"
    assert hinglish_response.json()["user"]["language"] == "hinglish"


def test_patch_invalid_language_is_rejected():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"user": {"language": "pirate"}},
    )

    clear_overrides()
    assert response.status_code == 400


def test_patch_workspace_currency_updates_with_settings_manage():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            owner_permission_row(),
            user_preferences_row(),
            workspace_preferences_row("USD"),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"workspace": {"currency": "usd"}},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["workspace"]["currency"] == "USD"


def test_patch_workspace_currency_returns_403_without_settings_manage():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            staff_permission_row({"settings": {"view": True, "manage": False}}),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"workspace": {"currency": "USD"}},
    )

    clear_overrides()
    assert response.status_code == 403


def test_patch_user_preferences_does_not_require_settings_manage():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(language="hindi"),
            workspace_preferences_row(),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.patch(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"user": {"language": "hindi"}},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["user"]["language"] == "hindi"


def test_response_does_not_expose_internal_token_secret_or_env_data():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *context_rows(workspace_id, profile_id, auth_user_id, membership_id),
            user_preferences_row(),
            workspace_preferences_row(),
        ],
    )
    install_overrides(connection, auth_user_id)
    client = TestClient(app)

    response = client.get(
        "/api/v1/settings/preferences",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    response_text = str(response.json()).lower()
    assert "token" not in response_text
    assert "secret" not in response_text
    assert "env" not in response_text
    assert "id" not in response.json()["user"]
    assert "id" not in response.json()["workspace"]
