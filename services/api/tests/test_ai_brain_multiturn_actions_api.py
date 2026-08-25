from datetime import datetime, timedelta, timezone
from uuid import uuid4

from test_ai_brain_actions_api import clear_overrides, post_chat
from test_ai_brain_actions_execution_api import ExecutingFakeConnection, confirm_action


class MultiTurnFakeConnection(ExecutingFakeConnection):
    async def fetchrow(self, query, *args):
        normalized = " ".join(query.lower().split())
        if normalized.startswith("update ai_action_plans") and "set status = 'expired'" in normalized:
            for plan_id, row in list(self.action_plans.items()):
                if row["workspace_id"] == args[0] and row["user_profile_id"] == args[1] and row["status"] == "pending":
                    if row["expires_at"] <= datetime.now(timezone.utc):
                        updated = dict(row)
                        updated["status"] = "expired"
                        updated["updated_at"] = datetime.now(timezone.utc)
                        self.action_plans[plan_id] = updated
                        return {"id": plan_id}
            return None
        if (
            "from ai_action_plans" in normalized
            and "user_profile_id = $2" in normalized
            and "status = 'pending'" in normalized
        ):
            workspace_id, user_profile_id, conversation_id = args[0], args[1], args[2]
            for row in sorted(
                self.action_plans.values(),
                key=lambda item: (item["updated_at"], item["created_at"]),
                reverse=True,
            ):
                if row["workspace_id"] != workspace_id or row["user_profile_id"] != user_profile_id:
                    continue
                if row["conversation_id"] != conversation_id:
                    continue
                if row["status"] != "pending" or row["expires_at"] <= datetime.now(timezone.utc):
                    continue
                if row["action_type"] not in args[3]:
                    continue
                return row
            return None
        if normalized.startswith("update ai_action_plans") and "set payload = $3::jsonb" in normalized:
            row = self.action_plans.get(args[0])
            if not row or row["workspace_id"] != args[1] or row["status"] != "pending":
                return None
            updated = dict(row)
            updated["payload"] = args[2]
            updated["missing_details"] = args[3]
            updated["preview_summary"] = args[4]
            updated["updated_at"] = datetime.now(timezone.utc)
            self.action_plans[args[0]] = updated
            return updated
        return await super().fetchrow(query, *args)


def post_multiturn(connection, message, conversation_id="local-test"):
    from app.main import app
    from fastapi.testclient import TestClient
    from test_ai_brain_actions_api import install_overrides

    install_overrides(connection)
    client = TestClient(app)
    return client.post(
        "/api/v1/ai/brain/chat",
        headers={"X-Workspace-Id": str(connection.workspace_id)},
        json={"message": message, "conversation_id": conversation_id},
    )


def test_product_details_merge_until_confirmation_preview():
    clear_overrides()
    connection = MultiTurnFakeConnection()

    first = post_multiturn(connection, "Add product black-wings2")
    second = post_multiturn(connection, "price is 30000")
    third = post_multiturn(connection, "it is a web server")
    final = post_multiturn(connection, "ok add this")

    clear_overrides()
    assert first.status_code == 200
    assert first.json()["action_preview"] is None
    assert second.json()["action_preview"] is None
    assert third.json()["action_preview"] is None
    preview = final.json()["action_preview"]
    assert preview["action_type"] == "add_product"
    assert preview["payload"]["name"] == "black-wings2"
    assert preview["payload"]["unit"] == "Piece"
    assert preview["payload"]["price"] == "30000"
    assert preview["payload"]["category"] == "web server"
    assert connection.products == []


def test_pending_product_keeps_unit_default_piece_and_merges_stock_category():
    clear_overrides()
    connection = MultiTurnFakeConnection()

    post_multiturn(connection, "Add product black-wings2")
    post_multiturn(connection, "stock 1 and category web server")
    final = post_multiturn(connection, "add this")

    clear_overrides()
    preview = final.json()["action_preview"]
    assert preview["payload"]["unit"] == "Piece"
    assert preview["payload"]["stock_quantity"] == "1"
    assert preview["payload"]["category"] == "web server"


def test_multiturn_customer_merges_phone_email():
    clear_overrides()
    connection = MultiTurnFakeConnection()

    first = post_multiturn(connection, "Add Ahmed as customer")
    # Existing complete single-message behavior returns preview, but the pending plan can still be enriched.
    assert first.json()["action_preview"]["payload"]["name"] == "Ahmed"
    post_multiturn(connection, "phone is 9876543210")
    post_multiturn(connection, "email is test@example.com")
    final = post_multiturn(connection, "confirm this")

    clear_overrides()
    preview = final.json()["action_preview"]
    assert preview["payload"]["name"] == "Ahmed"
    assert preview["payload"]["phone"] == "9876543210"
    assert preview["payload"]["email"] == "test@example.com"


def test_multiturn_payment_asks_until_amount_and_type_are_present():
    clear_overrides()
    connection = MultiTurnFakeConnection()

    first = post_multiturn(connection, "Add payment")
    second = post_multiturn(connection, "amount is 5000")
    third = post_multiturn(connection, "it is received")

    clear_overrides()
    assert "amount" in first.json()["message"]
    assert second.json()["action_preview"] is None
    assert "whether this is payment received or expense" in second.json()["message"]
    preview = third.json()["action_preview"]
    assert preview["action_type"] == "add_payment"
    assert preview["confirmation_level"] == "strong"
    assert preview["payload"]["amount"] == "5000"
    assert preview["payload"]["type"] == "income"


def test_follow_up_details_do_not_attach_to_expired_plans():
    clear_overrides()
    connection = MultiTurnFakeConnection()
    post_multiturn(connection, "Add product black-wings2")
    plan = next(iter(connection.action_plans.values()))
    plan["expires_at"] = datetime.now(timezone.utc) - timedelta(minutes=1)

    response = post_multiturn(connection, "price is 30000")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"] is None
    assert all(row["status"] != "pending" for row in connection.action_plans.values())


def test_follow_up_details_do_not_attach_across_user_or_workspace():
    clear_overrides()
    connection = MultiTurnFakeConnection()
    post_multiturn(connection, "Add product black-wings2")
    connection.profile_id = uuid4()

    response = post_multiturn(connection, "price is 30000")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"] is None
    assert next(iter(connection.action_plans.values()))["payload"].get("price") is None


def test_permission_denied_prevents_pending_plan_creation_or_update():
    clear_overrides()
    connection = MultiTurnFakeConnection(
        permission_row={
            "role": "staff",
            "status": "active",
            "permissions": {
                "ask_ai": {"view": True, "manage": False},
                "products_stock": {"view": True, "manage": False},
            },
        },
    )

    response = post_multiturn(connection, "Add product black-wings2")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "You do not have permission to do this. Ask the business owner to update your access."
    assert connection.action_plans == {}


def test_no_action_executes_during_multiturn_planning_and_confirm_still_executes():
    clear_overrides()
    connection = MultiTurnFakeConnection()
    post_multiturn(connection, "Add product black-wings2")
    post_multiturn(connection, "price is 30000")
    preview_response = post_multiturn(connection, "ok add this")
    assert connection.products == []

    confirm_response = confirm_action(connection, preview_response.json()["action_preview"]["id"])

    clear_overrides()
    assert confirm_response.status_code == 200
    assert len(connection.products) == 1
    assert connection.products[0]["name"] == "black-wings2"


def test_normal_rag_question_still_works():
    from app.routers.v1 import ai as ai_router

    clear_overrides()
    connection = MultiTurnFakeConnection()

    async def fake_provider(**kwargs):
        return "Normal Ask AI response."

    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    response = post_multiturn(connection, "What should I focus on today?")
    ai_router.call_ai_provider = original

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Normal Ask AI response."


def test_read_only_memory_question_still_works():
    from test_ai_brain_memory_api import MemoryFakeConnection

    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_multiturn(connection, "Show low stock products")

    clear_overrides()
    assert response.status_code == 200
    assert "Low stock products:" in response.json()["message"]


def test_response_does_not_expose_raw_database_errors():
    clear_overrides()
    connection = MultiTurnFakeConnection()

    response = post_multiturn(connection, "Add product black-wings2")

    clear_overrides()
    serialized = str(response.json()).lower()
    assert response.status_code == 200
    assert "traceback" not in serialized
    assert "database" not in serialized
