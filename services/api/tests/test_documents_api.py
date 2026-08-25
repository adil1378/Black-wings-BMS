from datetime import datetime, timezone
from types import SimpleNamespace
from urllib import error as url_error
from uuid import uuid4

import asyncpg
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app
from app.routers.v1 import documents as documents_router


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


class MissingDocumentsTableConnection(FakeConnection):
    async def fetch(self, query, *args):
        self.calls.append((query, args))
        if "from business_documents" in query.lower():
            raise asyncpg.UndefinedTableError(
                'relation "business_documents" does not exist',
            )
        return await super().fetch(query, *args)


class MissingDocumentsSetupColumnConnection(FakeConnection):
    async def fetchrow(self, query, *args):
        self.calls.append((query, args))
        if "documents_setup_completed_at" in query.lower():
            raise asyncpg.UndefinedColumnError(
                'column "documents_setup_completed_at" does not exist',
            )
        if not self.fetchrow_results:
            return None
        return self.fetchrow_results.pop(0)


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


def test_documents_list_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/documents")

    assert response.status_code == 401


def test_documents_list_returns_workspace_scoped_metadata_safely():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    now = datetime.now(timezone.utc)
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {"documents_setup_completed_at": now},
        ],
        fetch_results=[
            [
                {
                    "id": document_id,
                    "title": "Policy",
                    "category": "Policies and SOPs",
                    "file_name": "policy.pdf",
                    "content_type": "application/pdf",
                    "size_bytes": 1024,
                    "status": "uploaded",
                    "created_at": now,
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

    response = client.get(
        "/api/v1/documents",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["setup_complete"] is True
    assert body["documents"][0] == {
        "id": str(document_id),
        "title": "Policy",
        "category": "Policies and SOPs",
        "file_name": "policy.pdf",
        "content_type": "application/pdf",
        "size_bytes": 1024,
        "status": "uploaded",
        "created_at": now.isoformat(),
    }
    query, args = connection.calls[2]
    query = query.lower()
    assert "from business_documents" in query
    assert "workspace_id = $1" in query
    assert "deleted_at is null" in query
    assert "category = $2" in query
    assert args == (workspace_id, None)
    forbidden_keys = {
        "token",
        "cookie",
        "authorization",
        "jwt",
        "secret",
        "storage_path",
        "uploaded_by",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_documents_list_returns_clean_error_when_table_missing():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = MissingDocumentsTableConnection(
        fetchrow_results=verified_context_connection(
            workspace_id,
            profile_id,
            auth_user_id,
            membership_id,
        ),
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/documents",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 503
    assert response.json() == {
        "detail": "Business documents database migration is not applied.",
    }


def test_documents_list_returns_clean_error_when_setup_column_missing():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = MissingDocumentsSetupColumnConnection(
        fetchrow_results=verified_context_connection(
            workspace_id,
            profile_id,
            auth_user_id,
            membership_id,
        ),
        fetch_results=[[]],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/documents",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 503
    assert response.json() == {
        "detail": "Business documents database migration is not applied.",
    }


def test_document_upload_creates_metadata_after_storage_upload(monkeypatch):
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    now = datetime.now(timezone.utc)
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "id": document_id,
                "title": "Product Sheet",
                "category": "Product Lists",
                "file_name": "products.csv",
                "content_type": "text/csv",
                "size_bytes": 18,
                "status": "uploaded",
                "created_at": now,
            },
        ],
    )
    uploaded_paths = []

    async def fake_upload_document_bytes(**kwargs):
        uploaded_paths.append(kwargs["storage_path"])

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    monkeypatch.setattr(
        documents_router,
        "upload_document_bytes",
        fake_upload_document_bytes,
    )
    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/documents/upload",
        headers={"X-Workspace-Id": str(workspace_id)},
        data={"category": "Product Lists", "title": "Product Sheet"},
        files={"file": ("products.csv", b"sku,name\n1,Demo\n", "text/csv")},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "Product Lists"
    assert body["file_name"] == "products.csv"
    assert uploaded_paths
    insert_query, insert_args = connection.calls[2]
    assert "insert into business_documents" in insert_query.lower()
    assert insert_args[1] == workspace_id
    assert insert_args[2] == profile_id
    assert str(workspace_id) in insert_args[6]


def test_txt_document_upload_creates_workspace_chunks(monkeypatch):
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    now = datetime.now(timezone.utc)
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "id": document_id,
                "title": "Operations Notes",
                "category": "Business Documents",
                "file_name": "operations.txt",
                "content_type": "text/plain",
                "size_bytes": 84,
                "status": "uploaded",
                "created_at": now,
            },
            None,
            {"id": uuid4()},
            {"id": document_id},
        ],
    )

    async def fake_upload_document_bytes(**kwargs):
        return None

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    monkeypatch.setattr(
        documents_router,
        "upload_document_bytes",
        fake_upload_document_bytes,
    )
    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/documents/upload",
        headers={"X-Workspace-Id": str(workspace_id)},
        data={"category": "Business Documents", "title": "Operations Notes"},
        files={
            "file": (
                "operations.txt",
                b"Daily operations checklist.\nFollow up with wholesale clients.",
                "text/plain",
            ),
        },
    )

    clear_overrides()
    assert response.status_code == 200
    document_insert_calls = [
        call for call in connection.calls
        if "insert into business_documents" in call[0].lower()
    ]
    assert document_insert_calls
    generated_document_id = document_insert_calls[0][1][0]
    chunk_insert_calls = [
        call for call in connection.calls
        if "insert into business_document_chunks" in call[0].lower()
    ]
    assert chunk_insert_calls
    _, chunk_args = chunk_insert_calls[0]
    assert chunk_args[0] == workspace_id
    assert chunk_args[1] == generated_document_id
    assert chunk_args[2] == 0
    assert "Daily operations checklist" in chunk_args[3]
    assert chunk_args[5] > 0
    assert chunk_args[6] is not None
    assert any(
        "text_extracted_at = now()" in query.lower()
        for query, _ in connection.calls
    )


def test_unsupported_document_upload_records_processing_error(monkeypatch):
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    now = datetime.now(timezone.utc)
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "id": document_id,
                "title": "Policy",
                "category": "Policies and SOPs",
                "file_name": "policy.pdf",
                "content_type": "application/pdf",
                "size_bytes": 32,
                "status": "uploaded",
                "created_at": now,
            },
            {"id": document_id},
        ],
    )

    async def fake_upload_document_bytes(**kwargs):
        return None

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    monkeypatch.setattr(
        documents_router,
        "upload_document_bytes",
        fake_upload_document_bytes,
    )
    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/documents/upload",
        headers={"X-Workspace-Id": str(workspace_id)},
        data={"category": "Policies and SOPs", "title": "Policy"},
        files={"file": ("policy.pdf", b"%PDF placeholder", "application/pdf")},
    )

    clear_overrides()
    assert response.status_code == 200
    document_insert_calls = [
        call for call in connection.calls
        if "insert into business_documents" in call[0].lower()
    ]
    assert document_insert_calls
    generated_document_id = document_insert_calls[0][1][0]
    processing_error_calls = [
        call for call in connection.calls
        if "processing_error = $3" in call[0].lower()
    ]
    assert processing_error_calls
    _, args = processing_error_calls[0]
    assert args == (
        generated_document_id,
        workspace_id,
        "Text extraction is not supported for this file type yet.",
    )
    assert not any(
        "insert into business_document_chunks" in query.lower()
        for query, _ in connection.calls
    )


def test_documents_list_filters_by_category():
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
            {"documents_setup_completed_at": None},
        ],
        fetch_results=[[]],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        "/api/v1/documents?category=Product%20Lists",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    query, args = connection.calls[2]
    assert "category = $2" in query.lower()
    assert args == (workspace_id, "Product Lists")


def test_document_upload_rejects_invalid_file_type():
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
        ),
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/documents/upload",
        headers={"X-Workspace-Id": str(workspace_id)},
        data={"category": "Other"},
        files={"file": ("script.exe", b"not allowed", "application/octet-stream")},
    )

    clear_overrides()
    assert response.status_code == 422
    assert response.json() == {"detail": "Document file type is not supported."}


def test_document_delete_soft_deletes_workspace_document(monkeypatch):
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    now = datetime.now(timezone.utc)
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "id": document_id,
                "title": None,
                "category": "Other",
                "file_name": "notes.txt",
                "content_type": "text/plain",
                "size_bytes": 12,
                "status": "deleted",
                "created_at": now,
                "storage_path": f"{workspace_id}/{document_id}/notes.txt",
            },
        ],
    )
    deleted_paths = []

    async def fake_delete_document_bytes(storage_path):
        deleted_paths.append(storage_path)

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    monkeypatch.setattr(
        documents_router,
        "delete_document_bytes",
        fake_delete_document_bytes,
    )
    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.delete(
        f"/api/v1/documents/{document_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    delete_query, delete_args = connection.calls[2]
    assert "update business_documents" in delete_query.lower()
    assert "workspace_id = $2" in delete_query.lower()
    assert delete_args == (document_id, workspace_id)
    chunk_delete_query, chunk_delete_args = connection.calls[3]
    assert "update business_document_chunks" in chunk_delete_query.lower()
    assert "workspace_id = $1" in chunk_delete_query.lower()
    assert chunk_delete_args == (workspace_id, document_id)
    assert deleted_paths == [f"{workspace_id}/{document_id}/notes.txt"]


def test_documents_setup_complete_updates_verified_workspace():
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
            {"id": workspace_id},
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
        "/api/v1/documents/setup-complete",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json() == {
        "workspace": {"id": str(workspace_id)},
        "setup_complete": True,
    }
    update_query, update_args = connection.calls[2]
    assert "update business_workspaces" in update_query.lower()
    assert "documents_setup_completed_at = coalesce" in update_query.lower()
    assert update_args == (workspace_id,)


def test_document_upload_rejects_oversized_file():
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
        ),
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/documents/upload",
        headers={"X-Workspace-Id": str(workspace_id)},
        data={"category": "Other"},
        files={"file": ("large.pdf", b"x" * (documents_router.MAX_DOCUMENT_SIZE_BYTES + 1), "application/pdf")},
    )

    clear_overrides()
    assert response.status_code == 413
    assert response.json() == {"detail": "Document file is too large."}


@pytest.mark.anyio
async def test_document_storage_missing_config_returns_clean_error(monkeypatch):
    monkeypatch.setattr(
        documents_router,
        "get_settings",
        lambda: SimpleNamespace(
            supabase_url="",
            supabase_service_role_key=None,
        ),
    )

    with pytest.raises(Exception) as exc_info:
        await documents_router.upload_document_bytes(
            storage_path="workspace/document/file.txt",
            content=b"hello",
            content_type="text/plain",
        )

    exc = exc_info.value
    assert getattr(exc, "status_code", None) == 503
    assert exc.detail == (
        "Document storage is not configured. Missing SUPABASE_URL or "
        "SUPABASE_SERVICE_ROLE_KEY."
    )


@pytest.mark.anyio
async def test_document_storage_present_does_not_false_report_missing(monkeypatch):
    seen_headers = {}

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

    def fake_urlopen(request, timeout):
        seen_headers["authorization"] = request.headers.get("Authorization")
        seen_headers["apikey"] = request.headers.get("Apikey")
        return FakeResponse()

    monkeypatch.setattr(
        documents_router,
        "get_settings",
        lambda: SimpleNamespace(
            supabase_url="https://example.supabase.co",
            supabase_service_role_key=SecretStr("service-role"),
        ),
    )
    monkeypatch.setattr(documents_router.url_request, "urlopen", fake_urlopen)

    await documents_router.upload_document_bytes(
        storage_path="workspace/document/file.txt",
        content=b"hello",
        content_type="text/plain",
    )

    assert seen_headers["authorization"] == "Bearer service-role"
    assert seen_headers["apikey"] == "service-role"


@pytest.mark.anyio
async def test_document_storage_bucket_missing_returns_clean_error(monkeypatch):
    def fake_urlopen(request, timeout):
        raise url_error.HTTPError(
            request.full_url,
            404,
            "not found",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(
        documents_router,
        "get_settings",
        lambda: SimpleNamespace(
            supabase_url="https://example.supabase.co",
            supabase_service_role_key=SecretStr("service-role"),
        ),
    )
    monkeypatch.setattr(documents_router.url_request, "urlopen", fake_urlopen)

    with pytest.raises(Exception) as exc_info:
        await documents_router.upload_document_bytes(
            storage_path="workspace/document/file.txt",
            content=b"hello",
            content_type="text/plain",
        )

    exc = exc_info.value
    assert getattr(exc, "status_code", None) == 503
    assert exc.detail == "Document storage bucket business-documents is missing."


@pytest.mark.anyio
async def test_document_storage_unauthorized_returns_clean_error(monkeypatch):
    def fake_urlopen(request, timeout):
        raise url_error.HTTPError(
            request.full_url,
            403,
            "forbidden",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(
        documents_router,
        "get_settings",
        lambda: SimpleNamespace(
            supabase_url="https://example.supabase.co",
            supabase_service_role_key=SecretStr("service-role"),
        ),
    )
    monkeypatch.setattr(documents_router.url_request, "urlopen", fake_urlopen)

    with pytest.raises(Exception) as exc_info:
        await documents_router.upload_document_bytes(
            storage_path="workspace/document/file.txt",
            content=b"hello",
            content_type="text/plain",
        )

    exc = exc_info.value
    assert getattr(exc, "status_code", None) == 503
    assert exc.detail == "Document storage service role key is invalid or unauthorized."


def test_document_delete_blocks_document_outside_workspace():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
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
        f"/api/v1/documents/{document_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 404
    delete_query, delete_args = connection.calls[2]
    assert "workspace_id = $2" in delete_query.lower()
    assert delete_args == (document_id, workspace_id)
