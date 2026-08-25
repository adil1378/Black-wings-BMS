from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app
from app.routers.v1 import ai as ai_router


class FakeConnection:
    enforce_staff_permissions = True

    def __init__(self, *, permission_row=None):
        self.auth_user_id = uuid4()
        self.profile_id = uuid4()
        self.workspace_id = uuid4()
        self.membership_id = uuid4()
        self.permission_row = permission_row
        self.action_plans = {}
        self.action_history = []
        self.calls = []
        self.business_mutation_queries = []

    async def fetchrow(self, query, *args):
        self.calls.append((query, args))
        normalized = " ".join(query.lower().split())
        if "from user_profiles" in normalized:
            return {"id": self.profile_id, "auth_user_id": self.auth_user_id}
        if "from workspace_memberships" in normalized and "business_staff_members" not in normalized:
            return {
                "id": self.membership_id,
                "workspace_id": self.workspace_id,
                "user_profile_id": self.profile_id,
            }
        if "from business_workspaces" in normalized:
            return {
                "name": "Black Wings Demo",
                "business_type": "Retail",
                "industry": "Food",
                "team_size": "2-10",
                "location": "Aurangabad",
            }
        if "from business_staff_members" in normalized and "select role, status, permissions" in normalized:
            return self.permission_row
        if normalized.startswith("insert into ai_action_plans"):
            return self._insert_action_plan(args)
        if "from ai_action_plans" in normalized:
            return self.action_plans.get(args[0])
        if normalized.startswith("update ai_action_plans") and "set status = 'confirmed'" in normalized:
            row = self.action_plans.get(args[0])
            if not row or row["workspace_id"] != args[1] or row["status"] != "pending":
                return None
            updated = dict(row)
            updated["status"] = "confirmed"
            updated["confirmed_at"] = datetime.now(timezone.utc)
            updated["updated_at"] = datetime.now(timezone.utc)
            self.action_plans[args[0]] = updated
            return updated
        if normalized.startswith("update ai_action_plans") and "set status = 'cancelled'" in normalized:
            row = self.action_plans.get(args[0])
            if not row or row["workspace_id"] != args[1] or row["status"] != "pending":
                return None
            updated = dict(row)
            updated["status"] = "cancelled"
            updated["cancelled_at"] = datetime.now(timezone.utc)
            updated["updated_at"] = datetime.now(timezone.utc)
            self.action_plans[args[0]] = updated
            return updated
        if normalized.startswith("insert into ai_action_history"):
            history_id = uuid4()
            self.action_history.append(
                {
                    "id": history_id,
                    "workspace_id": args[0],
                    "user_profile_id": args[1],
                    "action_plan_id": args[2],
                    "action_type": args[3],
                    "permission_key": args[4],
                    "permission_action": args[5],
                    "payload": args[6],
                    "status": args[7],
                    "result": args[8],
                }
            )
            return {"id": history_id}
        if any(
            target in normalized
            for target in (
                "insert into catalog_products",
                "insert into client_hub_clients",
                "insert into money_transactions",
                "update user_app_preferences",
                "update workspace_app_preferences",
            )
        ):
            self.business_mutation_queries.append(query)
        return None

    async def fetch(self, query, *args):
        self.calls.append((query, args))
        return []

    def _insert_action_plan(self, args):
        now = datetime.now(timezone.utc)
        plan_id = uuid4()
        row = {
            "id": plan_id,
            "workspace_id": args[0],
            "user_profile_id": args[1],
            "conversation_id": args[2],
            "action_type": args[3],
            "permission_key": args[4],
            "permission_action": args[5],
            "payload": args[6],
            "preview_summary": args[7],
            "missing_details": args[8],
            "confirmation_level": args[9],
            "status": "pending",
            "expires_at": args[10],
            "confirmed_at": None,
            "cancelled_at": None,
            "created_at": now,
            "updated_at": now,
        }
        self.action_plans[plan_id] = row
        return row


def clear_overrides():
    app.dependency_overrides.clear()


def install_overrides(connection):
    async def override_auth():
        return AuthContext(auth_user_id=connection.auth_user_id)

    async def override_connection():
        return connection

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection


def post_chat(connection, message):
    install_overrides(connection)
    client = TestClient(app)
    return client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(connection.workspace_id)},
        json={"message": message, "conversation_id": "local-test"},
    )


def test_normal_ai_brain_chat_without_action_still_works():
    clear_overrides()
    connection = FakeConnection()

    async def fake_provider(**kwargs):
        return "Here is a normal Ask AI answer."

    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider

    response = post_chat(connection, "What should I focus on today?")

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "Here is a normal Ask AI answer."
    assert body["action_preview"] is None


def test_add_product_command_returns_action_preview():
    clear_overrides()
    connection = FakeConnection()

    response = post_chat(connection, "Add Chicken product, 45 kg, price 220")

    clear_overrides()
    assert response.status_code == 200
    preview = response.json()["action_preview"]
    assert preview["action_type"] == "add_product"
    assert preview["permission_key"] == "products_stock"
    assert preview["permission_action"] == "manage"
    assert preview["confirmation_level"] == "normal"
    assert preview["payload"]["name"] == "Chicken"
    assert preview["payload"]["unit"] == "Kg"
    assert preview["payload"]["stock_quantity"] == "45"
    assert preview["payload"]["price"] == "220"
    assert connection.business_mutation_queries == []


def test_add_customer_command_returns_action_preview():
    clear_overrides()
    connection = FakeConnection()

    response = post_chat(connection, "Add Ahmed as customer")

    clear_overrides()
    assert response.status_code == 200
    preview = response.json()["action_preview"]
    assert preview["action_type"] == "add_customer"
    assert preview["payload"]["name"] == "Ahmed"
    assert preview["permission_key"] == "customers"
    assert preview["confirmation_level"] == "normal"
    assert connection.business_mutation_queries == []


def test_add_payment_command_returns_strong_action_preview():
    clear_overrides()
    connection = FakeConnection()

    response = post_chat(connection, "Add 5000 rupees payment received today")

    clear_overrides()
    assert response.status_code == 200
    preview = response.json()["action_preview"]
    assert preview["action_type"] == "add_payment"
    assert preview["permission_key"] == "payments_bills"
    assert preview["confirmation_level"] == "strong"
    assert preview["payload"]["amount"] == "5000"
    assert preview["payload"]["type"] == "income"
    assert connection.business_mutation_queries == []


def test_update_language_command_returns_action_preview():
    clear_overrides()
    connection = FakeConnection()

    response = post_chat(connection, "Change language to Hinglish")

    clear_overrides()
    assert response.status_code == 200
    preview = response.json()["action_preview"]
    assert preview["action_type"] == "update_language"
    assert preview["permission_key"] == "settings"
    assert preview["permission_action"] == "manage"
    assert preview["payload"] == {"language": "hinglish"}
    assert connection.business_mutation_queries == []


def test_missing_details_returns_safe_question_and_no_plan():
    clear_overrides()
    connection = FakeConnection()

    response = post_chat(connection, "Add customer")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert "customer name" in body["message"]
    assert body["action_preview"] is None
    assert connection.action_plans == {}
    assert connection.business_mutation_queries == []


def test_permission_denied_returns_safe_message_and_no_plan():
    clear_overrides()
    connection = FakeConnection(
        permission_row={
            "role": "staff",
            "status": "active",
            "permissions": {
                "ask_ai": {"view": True, "manage": False},
                "products_stock": {"view": True, "manage": False},
            },
        },
    )

    response = post_chat(connection, "Add Chicken product, 45 kg, price 220")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "You do not have permission to do this. Ask the business owner to update your access."
    assert body["action_preview"] is None
    assert connection.action_plans == {}


def test_confirm_action_rechecks_permission_records_history_and_keeps_execution_disabled_for_unsupported_action():
    clear_overrides()
    connection = FakeConnection()
    create_response = post_chat(connection, "Change language to Hinglish")
    action_plan_id = create_response.json()["action_preview"]["id"]

    install_overrides(connection)
    client = TestClient(app)
    confirm_response = client.post(
        "/api/v1/ai/brain/actions/confirm",
        headers={"X-Workspace-Id": str(connection.workspace_id)},
        json={"action_plan_id": action_plan_id},
    )

    clear_overrides()
    assert confirm_response.status_code == 200
    body = confirm_response.json()
    assert body["status"] == "execution_disabled"
    assert body["execution_enabled"] is False
    assert body["message"] == "Action confirmation is saved, but execution is not enabled yet."
    assert [entry["status"] for entry in connection.action_history] == [
        "planned",
        "execution_disabled",
    ]
    assert connection.business_mutation_queries == []


def test_confirm_action_denied_if_permission_changes():
    clear_overrides()
    connection = FakeConnection()
    create_response = post_chat(connection, "Add Ahmed as customer")
    action_plan_id = create_response.json()["action_preview"]["id"]
    connection.permission_row = {
        "role": "staff",
        "status": "active",
        "permissions": {"customers": {"view": True, "manage": False}},
    }

    install_overrides(connection)
    client = TestClient(app)
    confirm_response = client.post(
        "/api/v1/ai/brain/actions/confirm",
        headers={"X-Workspace-Id": str(connection.workspace_id)},
        json={"action_plan_id": action_plan_id},
    )

    clear_overrides()
    assert confirm_response.status_code == 403
    assert len(connection.action_history) == 1
    assert connection.action_plans[next(iter(connection.action_plans))]["status"] == "pending"


def test_expired_and_cancelled_plans_cannot_be_confirmed():
    clear_overrides()
    expired_connection = FakeConnection()
    expired_response = post_chat(expired_connection, "Add Ahmed as customer")
    expired_plan_id = expired_response.json()["action_preview"]["id"]
    expired_connection.action_plans[next(iter(expired_connection.action_plans))]["expires_at"] = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )

    install_overrides(expired_connection)
    client = TestClient(app)
    expired_confirm = client.post(
        "/api/v1/ai/brain/actions/confirm",
        headers={"X-Workspace-Id": str(expired_connection.workspace_id)},
        json={"action_plan_id": expired_plan_id},
    )
    assert expired_confirm.status_code == 403

    cancelled_connection = FakeConnection()
    cancelled_response = post_chat(cancelled_connection, "Add Ahmed as customer")
    cancelled_plan_id = cancelled_response.json()["action_preview"]["id"]
    cancelled_connection.action_plans[next(iter(cancelled_connection.action_plans))]["status"] = "cancelled"

    install_overrides(cancelled_connection)
    client = TestClient(app)
    cancelled_confirm = client.post(
        "/api/v1/ai/brain/actions/confirm",
        headers={"X-Workspace-Id": str(cancelled_connection.workspace_id)},
        json={"action_plan_id": cancelled_plan_id},
    )

    clear_overrides()
    assert cancelled_confirm.status_code == 403


def test_response_does_not_expose_secrets_or_internal_errors():
    clear_overrides()
    connection = FakeConnection()

    response = post_chat(connection, "Add 5000 rupees payment received today")

    clear_overrides()
    assert response.status_code == 200
    serialized = str(response.json()).lower()
    forbidden = {"token", "authorization", "cookie", "jwt", "secret", "storage_path"}
    assert forbidden.isdisjoint(serialized)
