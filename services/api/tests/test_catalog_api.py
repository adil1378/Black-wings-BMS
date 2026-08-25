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


def test_catalog_foundation_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/catalog/foundation")

    assert response.status_code == 401


def test_catalog_foundation_returns_safe_empty_contract_for_verified_workspace():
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
        "/api/v1/catalog/foundation",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {"id": str(workspace_id)},
        "module": "catalog",
        "status": "foundation",
        "products": {"status": "empty", "items": []},
        "categories": {"status": "empty", "items": []},
        "pricing": {"status": "empty", "items": []},
        "inventory": {"status": "empty", "items": []},
        "data_contract": {"status": "deferred", "items": []},
    }
    assert "from user_profiles" in connection.calls[0][0]
    assert "from workspace_memberships" in connection.calls[1][0]
    queried_sql = " ".join(call[0].lower() for call in connection.calls)
    assert "product" not in queried_sql
    assert "catalog" not in queried_sql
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


def test_catalog_foundation_rejects_unauthorized_workspace_hint_safely():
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
        "/api/v1/catalog/foundation",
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


def test_catalog_foundation_uses_current_workspace_resolution_without_hint():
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

    response = client.get("/api/v1/catalog/foundation")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["workspace"] == {"id": str(workspace_id)}
    assert body["products"] == {"status": "empty", "items": []}
    assert connection.calls[1][1] == (profile_id,)


def test_catalog_foundation_uses_preferred_workspace_without_hint():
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

    response = client.get("/api/v1/catalog/foundation")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["workspace"] == {"id": str(workspace_id)}


def test_catalog_products_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/catalog/products")

    assert response.status_code == 401


def test_catalog_products_returns_empty_workspace_scoped_list_safely():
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
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {"id": str(workspace_id)},
        "products": [],
    }
    assert connection.calls[2][1] == (workspace_id, None, None, None)
    query = connection.calls[2][0].lower()
    assert "from catalog_products" in query
    assert "workspace_id = $1" in query
    assert "deleted_at is null" in query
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


def test_catalog_products_returns_safe_summaries_without_cross_workspace_fields():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
        fetch_results=[
            [
                {
                    "id": product_id,
                    "name": "Starter Service",
                    "slug": "starter-service",
                    "sku": None,
                    "description": None,
                    "type": "service",
                    "status": "active",
                    "unit": "hour",
                    "amount_minor": 2500,
                    "currency_code": "USD",
                    "quantity_on_hand": 5,
                    "low_stock_threshold": 2,
                    "category_ids": [],
                    "category_names": [],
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
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {"id": str(workspace_id)},
        "products": [
            {
                "id": str(product_id),
                "name": "Starter Service",
                "slug": "starter-service",
                "sku": None,
                "description": None,
                "type": "service",
                "status": "active",
                "unit": "hour",
                "price": "25",
                "currency": "USD",
                "stock_quantity": "5",
                "low_stock_threshold": "2",
                "category_ids": [],
                "category_names": [],
            },
        ],
    }
    forbidden_keys = {
        "workspace_id",
        "created_by_profile_id",
        "updated_by_profile_id",
        "deleted_at",
        "membership_id",
        "permissions",
        "role_permissions",
        "secret",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())


def test_catalog_products_rejects_unauthorized_workspace_hint_safely():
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
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(requested_workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 403
    assert response.json() == {"detail": "Active workspace membership was not found."}


def test_catalog_product_create_uses_verified_workspace_and_profile():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
            {
                "id": product_id,
                "name": "Starter Product",
                "slug": "starter-product",
                "sku": "STARTER-1",
                "description": "Starter product summary",
                "type": "product",
                "status": "active",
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

    response = client.post(
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Starter Product",
            "slug": "starter-product",
            "sku": "STARTER-1",
            "description": "Starter product summary",
            "type": "product",
            "status": "active",
        },
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json() == {
        "id": str(product_id),
        "name": "Starter Product",
        "slug": "starter-product",
        "sku": "STARTER-1",
        "description": "Starter product summary",
        "type": "product",
        "status": "active",
        "unit": "unit",
        "price": None,
        "currency": None,
        "stock_quantity": None,
        "low_stock_threshold": None,
        "category_ids": [],
        "category_names": [],
    }
    insert_query, insert_args = connection.calls[2]
    assert "insert into catalog_products" in insert_query.lower()
    assert "workspace_id" in insert_query.lower()
    assert "created_by_profile_id" in insert_query.lower()
    assert insert_args[0] == workspace_id
    assert insert_args[-1] == profile_id


def test_catalog_product_update_is_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
            {
                "id": product_id,
                "name": "Updated Product",
                "slug": "updated-product",
                "sku": None,
                "description": "Updated summary",
                "type": "service",
                "status": "draft",
                "unit": "unit",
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
        f"/api/v1/catalog/products/{product_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Updated Product",
            "slug": "updated-product",
            "sku": None,
            "description": "Updated summary",
            "type": "service",
            "status": "draft",
        },
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(product_id)
    assert body["name"] == "Updated Product"
    update_query, update_args = connection.calls[2]
    query = update_query.lower()
    assert "update catalog_products" in query
    assert "workspace_id = $2" in query
    assert "deleted_at is null" in query
    assert update_args[0] == product_id
    assert update_args[1] == workspace_id
    assert update_args[-1] == profile_id


def test_catalog_product_delete_soft_deletes_workspace_scoped_product():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
            {
                "id": product_id,
                "name": "Archived Product",
                "slug": "archived-product",
                "sku": None,
                "description": None,
                "type": "product",
                "status": "archived",
                "unit": "unit",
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

    response = client.delete(
        f"/api/v1/catalog/products/{product_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["id"] == str(product_id)
    delete_query, delete_args = connection.calls[2]
    query = delete_query.lower()
    assert "update catalog_products" in query
    assert "deleted_at = now()" in query
    assert "workspace_id = $2" in query
    assert "deleted_at is null" in query
    assert delete_args == (product_id, workspace_id, profile_id)


def test_catalog_categories_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.get("/api/v1/catalog/categories")

    assert response.status_code == 401


def test_catalog_categories_returns_empty_workspace_scoped_list_safely():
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
        "/api/v1/catalog/categories",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {"id": str(workspace_id)},
        "categories": [],
    }
    assert connection.calls[2][1] == (workspace_id,)
    query = connection.calls[2][0].lower()
    assert "from catalog_categories" in query
    assert "workspace_id = $1" in query
    assert "deleted_at is null" in query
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


def test_catalog_categories_returns_safe_summaries_without_cross_workspace_fields():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    category_id = uuid4()
    parent_category_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {
                "id": membership_id,
                "workspace_id": workspace_id,
                "user_profile_id": profile_id,
            },
        ],
        fetch_results=[
            [
                {
                    "id": category_id,
                    "parent_category_id": parent_category_id,
                    "name": "Services",
                    "slug": "services",
                    "description": None,
                    "status": "active",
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
        "/api/v1/catalog/categories",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "workspace": {"id": str(workspace_id)},
        "categories": [
            {
                "id": str(category_id),
                "parent_category_id": str(parent_category_id),
                "name": "Services",
                "slug": "services",
                "description": None,
                "status": "active",
            },
        ],
    }
    forbidden_keys = {
        "workspace_id",
        "created_by_profile_id",
        "updated_by_profile_id",
        "deleted_at",
        "membership_id",
        "permissions",
        "role_permissions",
        "secret",
    }
    assert forbidden_keys.isdisjoint(str(body).lower())




def test_catalog_products_support_search_status_category_price_and_stock():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    category_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {"id": membership_id, "workspace_id": workspace_id, "user_profile_id": profile_id},
        ],
        fetch_results=[[
            {
                "id": product_id,
                "name": "Premium Widget",
                "slug": "premium-widget",
                "sku": "WIDGET-1",
                "description": "High value widget",
                "type": "product",
                "status": "active",
                "unit": "box",
                "amount_minor": 1999,
                "currency_code": "USD",
                "quantity_on_hand": 3,
                "low_stock_threshold": 5,
                "category_ids": [category_id],
                "category_names": ["Widgets"],
            },
        ]],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.get(
        f"/api/v1/catalog/products?search=Widget&status=active&category_id={category_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert response.status_code == 200
    product = response.json()["products"][0]
    assert product["price"] == "19.99"
    assert product["currency"] == "USD"
    assert product["stock_quantity"] == "3"
    assert product["low_stock_threshold"] == "5"
    assert product["category_ids"] == [str(category_id)]
    query, args = connection.calls[2]
    assert "catalog_prices" in query.lower()
    assert "catalog_inventory" in query.lower()
    assert "catalog_product_categories" in query.lower()
    assert args == (workspace_id, "active", "Widget", category_id)


def test_catalog_product_create_accepts_price_stock_and_categories():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    product_id = uuid4()
    category_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {"id": membership_id, "workspace_id": workspace_id, "user_profile_id": profile_id},
            {
                "id": product_id,
                "name": "Stocked Product",
                "slug": "stocked-product",
                "sku": "STOCK-1",
                "description": "Tracked stock",
                "type": "product",
                "status": "active",
                "unit": "case",
            },
            {"id": uuid4()}, {"id": uuid4()}, {"id": uuid4()}, {"id": uuid4()},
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
        "/api/v1/catalog/products",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "name": "Stocked Product",
            "slug": "stocked-product",
            "sku": "STOCK-1",
            "description": "Tracked stock",
            "type": "product",
            "status": "active",
            "unit": "case",
            "price": "42.50",
            "currency": "USD",
            "stock_quantity": "8",
            "low_stock_threshold": "3",
            "category_ids": [str(category_id)],
        },
    )

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["price"] == "42.50"
    assert body["currency"] == "USD"
    assert body["stock_quantity"] == "8"
    assert body["low_stock_threshold"] == "3"
    assert body["category_ids"] == [str(category_id)]
    queries = " ".join(call[0].lower() for call in connection.calls)
    assert "insert into catalog_prices" in queries
    assert "insert into catalog_inventory" in queries
    assert "insert into catalog_product_categories" in queries


def test_catalog_category_create_update_delete_are_workspace_scoped():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    category_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            {"id": profile_id, "auth_user_id": auth_user_id},
            {"id": membership_id, "workspace_id": workspace_id, "user_profile_id": profile_id},
            {"id": category_id, "parent_category_id": None, "name": "Retail", "slug": "retail", "description": "Retail category", "status": "active"},
            {"id": profile_id, "auth_user_id": auth_user_id},
            {"id": membership_id, "workspace_id": workspace_id, "user_profile_id": profile_id},
            {"id": category_id, "parent_category_id": None, "name": "Retail Updated", "slug": "retail-updated", "description": "Updated", "status": "active"},
            {"id": profile_id, "auth_user_id": auth_user_id},
            {"id": membership_id, "workspace_id": workspace_id, "user_profile_id": profile_id},
            {"id": category_id, "parent_category_id": None, "name": "Retail Updated", "slug": "retail-updated", "description": "Updated", "status": "archived"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    create_response = client.post(
        "/api/v1/catalog/categories",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Retail", "slug": "retail", "description": "Retail category"},
    )
    update_response = client.patch(
        f"/api/v1/catalog/categories/{category_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"name": "Retail Updated", "slug": "retail-updated", "description": "Updated"},
    )
    delete_response = client.delete(
        f"/api/v1/catalog/categories/{category_id}",
        headers={"X-Workspace-Id": str(workspace_id)},
    )

    clear_overrides()
    assert create_response.status_code == 200
    assert update_response.status_code == 200
    assert delete_response.status_code == 200
    assert create_response.json()["description"] == "Retail category"
    assert update_response.json()["name"] == "Retail Updated"
    assert delete_response.json()["status"] == "archived"
    queries = " ".join(call[0].lower() for call in connection.calls)
    assert "insert into catalog_categories" in queries
    assert "update catalog_categories" in queries
    assert "workspace_id = $2" in queries


