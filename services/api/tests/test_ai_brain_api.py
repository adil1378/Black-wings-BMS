from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app
from app.routers.v1 import ai as ai_router
from app.services.document_retrieval import (
    MAX_CHUNK_CONTENT_CHARS,
    MAX_RETRIEVED_CHUNKS,
)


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


def test_ai_brain_chat_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.post("/api/v1/ai/brain/chat", json={"message": "Hello"})

    assert response.status_code == 401


def test_ai_provider_responses_payload_uses_developer_role():
    payload = ai_router._provider_payload(
        model="gpt-5.4",
        system_prompt="System instructions",
        user_message="Hello",
        wire_api="responses",
    )

    assert payload["model"] == "gpt-5.4"
    assert payload["input"][0] == {
        "role": "developer",
        "content": "System instructions",
    }
    assert payload["input"][1] == {"role": "user", "content": "Hello"}
    assert ai_router._provider_url(
        "https://codex-everywhere.in/",
        "responses",
    ) == "https://codex-everywhere.in/v1/responses"


def test_ai_provider_extracts_responses_output_text():
    content = ai_router._extract_provider_content(
        {"output_text": "  Ready.  "},
        "responses",
    )

    assert content == "Ready."


def test_ai_brain_chat_requires_non_empty_message():
    clear_overrides()
    auth_user_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection()

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post("/api/v1/ai/brain/chat", json={"message": ""})

    clear_overrides()
    assert response.status_code == 422


def test_ai_brain_chat_returns_clean_error_when_llm_missing():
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
            {
                "name": "Black Wings Demo",
                "business_type": "Services",
                "industry": "Retail",
                "team_size": "2-10",
                "location": "Lahore",
            },
        ],
        fetch_results=[[]],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def missing_provider(**kwargs):
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not configured yet.",
        )

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = missing_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"message": "What do you know?"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 503
    assert response.json() == {"detail": "AI service is not configured yet."}


def test_ai_brain_chat_uses_workspace_and_document_metadata_safely():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    captured = {}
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
                "name": "Black Wings Demo",
                "business_type": "Services",
                "industry": "Retail",
                "team_size": "2-10",
                "location": "Lahore",
            },
        ],
        fetch_results=[
            [
                {
                    "title": "Product Sheet",
                    "category": "Product Lists",
                    "file_name": "products.csv",
                    "status": "uploaded",
                    "created_at": now,
                }
            ]
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "I can use your business profile and uploaded document list."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"message": "What do you know about my setup?", "conversation_id": "local-1"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "I can use your business profile and uploaded document list."
    assert body["conversation_id"] == "local-1"
    assert body["workspace"]["name"] == "Black Wings Demo"
    assert body["documents"] == [
        {
            "title": "Product Sheet",
            "category": "Product Lists",
            "file_name": "products.csv",
            "status": "uploaded",
        }
    ]
    assert body["sources"] == []
    assert "Product Sheet" in captured["system_prompt"]
    assert "Do not claim you read" in captured["system_prompt"]
    assert "Avoid technical or internal system wording" in captured["system_prompt"]
    query = connection.calls[3][0].lower()
    assert "from business_documents" in query
    assert "workspace_id = $1" in query
    assert connection.calls[3][1] == (workspace_id,)
    forbidden = {"token", "authorization", "cookie", "jwt", "secret", "storage_path"}
    assert forbidden.isdisjoint(str(body).lower())


def test_ai_brain_chat_retrieves_workspace_chunks_with_sources():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    captured = {}
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Black Wings Demo",
                "business_type": "Services",
                "industry": "Retail",
                "team_size": "2-10",
                "location": "Lahore",
            },
        ],
        fetch_results=[
            [
                {
                    "title": "Returns Policy",
                    "category": "Policies and SOPs",
                    "file_name": "returns.txt",
                    "status": "uploaded",
                }
            ],
            [
                {
                    "document_id": document_id,
                    "title": "Returns Policy",
                    "file_name": "returns.txt",
                    "category": "Policies and SOPs",
                    "chunk_index": 2,
                    "content_text": "Customers may return unopened products within 14 days.",
                }
            ],
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "Returns are accepted within 14 days."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"message": "What is our returns policy?"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["message"].endswith("Source: returns.txt")
    assert "chunk 2" not in body["message"]
    assert body["sources"] == [
        {
            "document_id": str(document_id),
            "title": "Returns Policy",
            "file_name": "returns.txt",
            "chunk_index": 2,
        }
    ]
    assert "Customers may return unopened products within 14 days." in captured[
        "system_prompt"
    ]
    assert "[Document: Returns Policy (returns.txt)]" in captured[
        "system_prompt"
    ]
    retrieval_query, retrieval_args = connection.calls[4]
    normalized_query = retrieval_query.lower()
    assert "from business_document_chunks c" in normalized_query
    assert "join business_documents d" in normalized_query
    assert "c.workspace_id = $1" in normalized_query
    assert "d.workspace_id = $1" in normalized_query
    assert "c.deleted_at is null" in normalized_query
    assert "d.deleted_at is null" in normalized_query
    assert "limit $4" in normalized_query
    assert retrieval_args[0] == workspace_id
    assert retrieval_args[2] == MAX_CHUNK_CONTENT_CHARS
    assert retrieval_args[3] == MAX_RETRIEVED_CHUNKS
    assert "returns" in retrieval_args[1]
    assert "policy" in retrieval_args[1]


def test_ai_brain_broad_business_question_keeps_profile_primary_and_compact_sources():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    document_id = uuid4()
    captured = {}
    long_chunk = "Demo operating note. " + ("sample detail " * 120)
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "Retail",
                "industry": "Food",
                "team_size": "2-10",
                "location": "Lahore",
            },
        ],
        fetch_results=[
            [
                {
                    "title": "Demo Business Notes",
                    "category": "Business Documents",
                    "file_name": "demo-business.txt",
                    "status": "uploaded",
                }
            ],
            [
                {
                    "document_id": document_id,
                    "title": "Demo Business Notes",
                    "file_name": "demo-business.txt",
                    "category": "Business Documents",
                    "chunk_index": 0,
                    "content_text": long_chunk,
                }
            ],
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "Adils Products is a food retail business in Lahore."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"message": "Tell me about my business"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["message"].count("Source:") == 1
    assert "\n\nSource: demo-business.txt" in body["message"]
    assert "chunk 0" not in body["message"]
    assert body["message"].count("looks like a demo document") == 1
    assert "Start from the business profile" in captured[
        "system_prompt"
    ]
    assert "Possible demo document" in captured["system_prompt"]
    assert "operational truth" not in captured["system_prompt"]
    assert "sample detail " * 80 not in captured["system_prompt"]
    retrieval_query, retrieval_args = connection.calls[4]
    assert "from business_document_chunks c" in retrieval_query.lower()
    assert retrieval_args[0] == workspace_id
    assert retrieval_args[3] == 2


def test_ai_brain_chat_is_honest_when_no_relevant_chunks_match():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    captured = {}
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Black Wings Demo",
                "business_type": "Services",
                "industry": "Retail",
                "team_size": "2-10",
                "location": "Lahore",
            },
        ],
        fetch_results=[[], []],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "I couldn’t find this in your uploaded TXT documents yet."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"message": "What is our warranty duration?"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    assert response.json()["sources"] == []
    assert (
        "No matching uploaded TXT document text was found"
        in captured["system_prompt"]
    )
    assert "Do not claim you read" in captured["system_prompt"]


def test_ai_brain_style_prompt_uses_simple_local_business_language():
    prompt = ai_router.build_ai_business_brain_prompt(
        workspace=ai_router.AiBrainWorkspaceSummary(
            name="Adils Products",
            business_type="product",
            industry="Food",
            team_size="2-10",
            location="Aurangabad",
        ),
        documents=[],
        retrieved_chunks=[],
        broad_question=True,
    )

    assert "helpful business assistant, not a technical report" in prompt
    assert "If the user writes Hindi or Hinglish" in prompt
    assert "I couldn’t find this in your uploaded TXT documents yet." in prompt
    assert "Avoid technical or internal system wording" in prompt


def test_ai_brain_chat_rejects_unauthorized_workspace_hint_safely():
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

    response = client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(requested_workspace_id)},
        json={"message": "Hello"},
    )

    clear_overrides()
    assert response.status_code == 403
    assert response.json() == {"detail": "Active workspace membership was not found."}
