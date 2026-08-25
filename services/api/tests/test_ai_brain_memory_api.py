from datetime import date, datetime, timezone
from decimal import Decimal

from app.routers.v1 import ai as ai_router
from test_ai_brain_actions_api import FakeConnection, clear_overrides, post_chat
from test_ai_brain_actions_execution_api import confirm_action


class MemoryFakeConnection(FakeConnection):
    def __init__(self, *, permission_row=None):
        super().__init__(permission_row=permission_row)
        self.today_payment_row = {
            "payment_received": Decimal("5000"),
            "expenses": Decimal("1200"),
            "bills": Decimal("0"),
        }
        self.low_stock_rows = [
            {
                "name": "Chicken",
                "unit": "Kg",
                "quantity_on_hand": Decimal("3"),
                "low_stock_threshold": Decimal("5"),
            },
        ]
        self.customer_count = 12
        self.product_count = 8
        self.preference_row = {"language": "hinglish", "currency": "INR"}
        self.memory_actions = [
            {
                "action_type": "add_product",
                "status": "executed",
                "result": {"entity_type": "product", "message": "Product added successfully."},
                "created_at": datetime.now(timezone.utc),
                "executed_at": datetime.now(timezone.utc),
            },
            {
                "action_type": "add_customer",
                "status": "executed",
                "result": {"entity_type": "customer", "message": "Customer added successfully."},
                "created_at": datetime.now(timezone.utc),
                "executed_at": datetime.now(timezone.utc),
            },
        ]

    async def fetchrow(self, query, *args):
        normalized = " ".join(query.lower().split())
        if "from money_transactions" in normalized and "payment_received" in normalized:
            return self.today_payment_row
        if "from (select $1::uuid as user_profile_id" in normalized:
            return self.preference_row
        return await super().fetchrow(query, *args)

    async def fetch(self, query, *args):
        self.calls.append((query, args))
        normalized = " ".join(query.lower().split())
        if "from business_documents" in normalized:
            return []
        if "from catalog_products p join catalog_inventory" in normalized:
            return self.low_stock_rows
        if "from ai_action_history" in normalized:
            return self.memory_actions
        return []

    async def fetchval(self, query, *args):
        self.calls.append((query, args))
        normalized = " ".join(query.lower().split())
        if "from client_hub_clients" in normalized:
            return self.customer_count
        if "from catalog_products" in normalized:
            return self.product_count
        return 0


def test_what_did_i_add_today_returns_action_history_answer():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "What did I add today?")

    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert "Today you added:" in body["message"]
    assert "Product" in body["message"]
    assert body["action_preview"] is None
    assert connection.action_plans == {}


def test_show_latest_ai_actions_returns_recent_actions():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "Show latest AI actions")

    clear_overrides()
    assert response.status_code == 200
    assert "Latest AI actions:" in response.json()["message"]
    assert "Customer added successfully." in response.json()["message"]


def test_show_today_payment_uses_payments_view_permission():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "Show today's payment")

    clear_overrides()
    assert response.status_code == 200
    assert "Today's payment summary:" in response.json()["message"]
    assert "Payment received: ₹5,000" in response.json()["message"]


def test_show_low_stock_products_uses_products_view_permission():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "Show low stock products")

    clear_overrides()
    assert response.status_code == 200
    assert "Low stock products:" in response.json()["message"]
    assert "Chicken: 3 Kg left" in response.json()["message"]


def test_customer_count_uses_customers_view_permission():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "How many customers do I have?")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "You have 12 customers."


def test_product_count_uses_products_view_permission():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "How many products do I have?")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "You have 8 products."


def test_current_preferences_uses_settings_view_permission():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "What is my current language and currency?")

    clear_overrides()
    assert response.status_code == 200
    assert "Language: hinglish" in response.json()["message"]
    assert "Currency: INR" in response.json()["message"]


def test_permission_denied_returns_safe_ask_ai_message():
    clear_overrides()
    connection = MemoryFakeConnection(
        permission_row={
            "role": "staff",
            "status": "active",
            "permissions": {
                "ask_ai": {"view": True, "manage": False},
                "products_stock": {"view": False, "manage": False},
            },
        },
    )

    response = post_chat(connection, "Show low stock products")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "You do not have permission to view this. Ask the business owner to update your access."
    assert response.json()["action_preview"] is None


def test_read_only_memory_question_does_not_create_action_plan():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "Show latest AI actions")

    clear_overrides()
    assert response.status_code == 200
    assert connection.action_plans == {}
    assert response.json()["action_preview"] is None


def test_normal_rag_question_still_works():
    clear_overrides()
    connection = MemoryFakeConnection()

    async def fake_provider(**kwargs):
        return "Normal Ask AI answer."

    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider

    response = post_chat(connection, "What should I focus on today?")

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Normal Ask AI answer."


def test_add_product_command_still_returns_action_preview():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "Add Chicken product, 45 kg, price 220")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "add_product"


def test_confirm_add_product_still_executes_only_after_confirmation():
    from test_ai_brain_actions_execution_api import ExecutingFakeConnection

    clear_overrides()
    connection = ExecutingFakeConnection()
    create_response = post_chat(connection, "Add Chicken product, 45 kg, price 220")
    assert connection.products == []

    confirm_response = confirm_action(connection, create_response.json()["action_preview"]["id"])

    clear_overrides()
    assert confirm_response.status_code == 200
    assert confirm_response.json()["message"] == "Product added successfully."
    assert len(connection.products) == 1


def test_empty_data_returns_simple_no_records_message():
    clear_overrides()
    connection = MemoryFakeConnection()
    connection.today_payment_row = {
        "payment_received": Decimal("0"),
        "expenses": Decimal("0"),
        "bills": Decimal("0"),
    }
    connection.low_stock_rows = []
    connection.memory_actions = []

    payment_response = post_chat(connection, "Show today's payment")
    low_stock_response = post_chat(connection, "Show low stock products")
    actions_response = post_chat(connection, "What did I add today?")

    clear_overrides()
    assert payment_response.json()["message"] == "No payment records found for today."
    assert low_stock_response.json()["message"] == "No low stock products found."
    assert actions_response.json()["message"] == "No records found for today."


def test_memory_response_does_not_expose_raw_internal_errors():
    clear_overrides()
    connection = MemoryFakeConnection()

    response = post_chat(connection, "Show today payment")

    clear_overrides()
    serialized = str(response.json()).lower()
    forbidden = {"traceback", "authorization", "jwt", "secret", "storage_path"}
    assert response.status_code == 200
    assert forbidden.isdisjoint(serialized)
