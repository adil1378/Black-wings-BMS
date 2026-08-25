from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from test_ai_brain_actions_api import (
    FakeConnection,
    clear_overrides,
    install_overrides,
    post_chat,
)


class ExecutingFakeConnection(FakeConnection):
    def __init__(self, *, permission_row=None):
        super().__init__(permission_row=permission_row)
        self.products = []
        self.product_prices = []
        self.product_inventory = []
        self.customers = []
        self.money_transactions = []
        self.fail_next_business_insert = False

    async def fetchrow(self, query, *args):
        normalized = " ".join(query.lower().split())
        if normalized.startswith("update ai_action_plans") and "set status = 'executed'" in normalized:
            row = self.action_plans.get(args[0])
            if not row or row["workspace_id"] != args[1] or row["status"] != "confirmed":
                return None
            updated = dict(row)
            updated["status"] = "executed"
            updated["updated_at"] = datetime.now(timezone.utc)
            self.action_plans[args[0]] = updated
            return updated
        if normalized.startswith("update ai_action_plans") and "set status = 'failed'" in normalized:
            row = self.action_plans.get(args[0])
            if not row or row["workspace_id"] != args[1] or row["status"] != "confirmed":
                return None
            updated = dict(row)
            updated["status"] = "failed"
            updated["updated_at"] = datetime.now(timezone.utc)
            self.action_plans[args[0]] = updated
            return updated
        if normalized.startswith("insert into catalog_products"):
            if self.fail_next_business_insert:
                self.fail_next_business_insert = False
                raise RuntimeError("database exploded")
            product_id = uuid4()
            self.products.append(
                {
                    "id": product_id,
                    "workspace_id": args[0],
                    "name": args[1],
                    "slug": args[2],
                    "description": args[3],
                    "unit": args[4],
                    "created_by_profile_id": args[5],
                }
            )
            return {"id": product_id}
        if normalized.startswith("insert into catalog_prices"):
            price_id = uuid4()
            self.product_prices.append(
                {
                    "id": price_id,
                    "workspace_id": args[0],
                    "product_id": args[1],
                    "currency": args[2],
                    "amount_minor": args[3],
                }
            )
            return {"id": price_id}
        if normalized.startswith("insert into catalog_inventory"):
            inventory_id = uuid4()
            self.product_inventory.append(
                {
                    "id": inventory_id,
                    "workspace_id": args[0],
                    "product_id": args[1],
                    "quantity_on_hand": args[2],
                }
            )
            return {"id": inventory_id}
        if normalized.startswith("insert into client_hub_clients"):
            customer_id = uuid4()
            self.customers.append(
                {
                    "id": customer_id,
                    "workspace_id": args[0],
                    "created_by": args[1],
                    "name": args[2],
                    "phone": args[3],
                    "email": args[4],
                    "notes": args[5],
                }
            )
            return {"id": customer_id}
        if normalized.startswith("insert into money_transactions"):
            transaction_id = uuid4()
            self.money_transactions.append(
                {
                    "id": transaction_id,
                    "workspace_id": args[0],
                    "created_by": args[1],
                    "type": args[2],
                    "status": args[3],
                    "amount": args[4],
                    "currency": args[5],
                    "payment_method": args[6],
                    "counterparty_name": args[7],
                    "counterparty_type": args[8],
                    "category": args[9],
                    "note": args[10],
                    "transaction_date": args[11],
                }
            )
            return {"id": transaction_id}
        return await super().fetchrow(query, *args)


def confirm_action(connection, action_plan_id):
    install_overrides(connection)
    client = TestClient(app)
    return client.post(
        "/api/v1/ai/brain/actions/confirm",
        headers={"X-Workspace-Id": str(connection.workspace_id)},
        json={"action_plan_id": action_plan_id},
    )


def test_confirm_add_product_creates_product_after_confirmation():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Chicken product, 45 kg, price 220")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Product added successfully."
    assert response.json()["status"] == "executed"
    assert len(connection.products) == 1
    assert connection.products[0]["name"] == "Chicken"
    assert connection.products[0]["unit"] == "Kg"
    assert connection.product_prices[0]["currency"] == "INR"
    assert connection.product_prices[0]["amount_minor"] == 22000
    assert str(connection.product_inventory[0]["quantity_on_hand"]) == "45"


def test_confirm_add_customer_creates_customer_after_confirmation():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Ahmed as customer")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Customer added successfully."
    assert response.json()["status"] == "executed"
    assert len(connection.customers) == 1
    assert connection.customers[0]["name"] == "Ahmed"


def test_confirm_add_payment_creates_payment_after_confirmation():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add 5000 rupees payment received today")
    preview = create_response.json()["action_preview"]
    action_plan_id = preview["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert preview["confirmation_level"] == "strong"
    assert response.status_code == 200
    assert response.json()["message"] == "Payment added successfully."
    assert response.json()["status"] == "executed"
    assert len(connection.money_transactions) == 1
    assert connection.money_transactions[0]["type"] == "income"
    assert connection.money_transactions[0]["status"] == "paid"
    assert str(connection.money_transactions[0]["amount"]) == "5000"
    assert connection.money_transactions[0]["currency"] == "INR"


def test_add_payment_rejects_invalid_amount_during_execution():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add 5000 rupees payment received today")
    action_plan_id = create_response.json()["action_preview"]["id"]
    plan = connection.action_plans[next(iter(connection.action_plans))]
    plan["payload"] = {"type": "income", "amount": "-5"}

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert response.json()["message"] == "Could not complete this action. Please check the details and try again."
    assert connection.money_transactions == []
    assert connection.action_history[-1]["status"] == "failed"


def test_permission_denied_at_confirmation_prevents_execution():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Chicken product, 45 kg, price 220")
    action_plan_id = create_response.json()["action_preview"]["id"]
    connection.permission_row = {
        "role": "staff",
        "status": "active",
        "permissions": {
            "ask_ai": {"view": True, "manage": False},
            "products_stock": {"view": True, "manage": False},
        },
    }

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 403
    assert connection.products == []
    assert connection.action_plans[next(iter(connection.action_plans))]["status"] == "pending"


def test_duplicate_confirm_does_not_create_duplicate_records():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Ahmed as customer")
    action_plan_id = create_response.json()["action_preview"]["id"]

    first_response = confirm_action(connection, action_plan_id)
    second_response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert second_response.json()["message"] == "This action was already completed."
    assert len(connection.customers) == 1


def test_expired_and_cancelled_plan_cannot_execute():
    clear_overrides()
    expired_connection = ExecutingFakeConnection()
    expired_response = post_chat(expired_connection, "Add Ahmed as customer")
    expired_plan_id = expired_response.json()["action_preview"]["id"]
    expired_connection.action_plans[next(iter(expired_connection.action_plans))]["expires_at"] = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )

    expired_confirm = confirm_action(expired_connection, expired_plan_id)

    cancelled_connection = ExecutingFakeConnection()
    cancelled_response = post_chat(cancelled_connection, "Add Ahmed as customer")
    cancelled_plan_id = cancelled_response.json()["action_preview"]["id"]
    cancelled_connection.action_plans[next(iter(cancelled_connection.action_plans))]["status"] = "cancelled"

    cancelled_confirm = confirm_action(cancelled_connection, cancelled_plan_id)

    clear_overrides()
    assert expired_confirm.status_code == 403
    assert cancelled_confirm.status_code == 403
    assert expired_connection.customers == []
    assert cancelled_connection.customers == []


def test_action_history_records_executed_status():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Ahmed as customer")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert [entry["status"] for entry in connection.action_history] == ["planned", "executed"]
    assert connection.action_history[-1]["result"]["entity_type"] == "customer"


def test_action_history_records_failed_status_on_safe_validation_failure():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Ahmed as customer")
    action_plan_id = create_response.json()["action_preview"]["id"]
    connection.action_plans[next(iter(connection.action_plans))]["payload"] = {}

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert [entry["status"] for entry in connection.action_history] == ["planned", "failed"]
    assert connection.customers == []


def test_no_action_executes_during_chat_planning():
    clear_overrides()
    connection = ExecutingFakeConnection()

    response = post_chat(connection, "Add Chicken product, 45 kg, price 220")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "add_product"
    assert connection.products == []
    assert connection.customers == []
    assert connection.money_transactions == []


def test_existing_normal_ai_brain_chat_still_works():
    from app.routers.v1 import ai as ai_router

    clear_overrides()
    connection = ExecutingFakeConnection()

    async def fake_provider(**kwargs):
        return "Normal Ask AI response."

    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider

    response = post_chat(connection, "What should I focus on today?")

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Normal Ask AI response."
    assert response.json()["action_preview"] is None


def test_execution_response_does_not_expose_raw_internal_errors():
    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Chicken product, 45 kg, price 220")
    action_plan_id = create_response.json()["action_preview"]["id"]
    connection.fail_next_business_insert = True

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    serialized = str(response.json()).lower()
    assert response.json()["message"] == "Could not complete this action. Please try again."
    assert "database exploded" not in serialized
    assert "traceback" not in serialized
