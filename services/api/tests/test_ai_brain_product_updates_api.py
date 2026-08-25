from datetime import datetime, timezone
import json
from uuid import uuid4

from app.routers.v1 import ai as ai_router
from test_ai_brain_actions_api import clear_overrides, post_chat
from test_ai_brain_actions_execution_api import ExecutingFakeConnection, confirm_action


class ProductUpdateFakeConnection(ExecutingFakeConnection):
    def __init__(self, *, permission_row=None):
        super().__init__(permission_row=permission_row)
        self.existing_products = []
        self.price_updates = []
        self.inventory_updates = []
        self.unit_updates = []

    def add_existing_product(self, name: str, *, workspace_id=None):
        product = {
            "id": uuid4(),
            "workspace_id": workspace_id or self.workspace_id,
            "name": name,
            "unit": "Piece",
        }
        self.existing_products.append(product)
        return product

    async def fetch(self, query, *args):
        normalized = " ".join(query.lower().split())
        if "from catalog_products" in normalized and "lower(name) = lower($2)" in normalized:
            return [
                {"id": product["id"], "name": product["name"]}
                for product in self.existing_products
                if product["workspace_id"] == args[0] and product["name"].lower() == str(args[1]).lower()
            ][:5]
        if "from catalog_products" in normalized and "name ilike" in normalized:
            needle = str(args[1]).lower()
            return [
                {"id": product["id"], "name": product["name"]}
                for product in self.existing_products
                if product["workspace_id"] == args[0] and needle in product["name"].lower()
            ][:5]
        return await super().fetch(query, *args)

    async def fetchrow(self, query, *args):
        normalized = " ".join(query.lower().split())
        if normalized.startswith("update ai_action_plans") and "set status = 'expired'" in normalized:
            now = datetime.now(timezone.utc)
            for plan_id, row in list(self.action_plans.items()):
                if row["workspace_id"] == args[0] and row["user_profile_id"] == args[1] and row["status"] == "pending" and row["expires_at"] <= now:
                    updated = dict(row)
                    updated["status"] = "expired"
                    updated["updated_at"] = now
                    self.action_plans[plan_id] = updated
                    return {"id": plan_id}
            return None
        if "from ai_action_plans" in normalized and "action_type = any" in normalized:
            now = datetime.now(timezone.utc)
            action_types = set(args[3])
            matches = [
                row
                for row in self.action_plans.values()
                if row["workspace_id"] == args[0]
                and row["user_profile_id"] == args[1]
                and row["conversation_id"] == args[2]
                and row["status"] == "pending"
                and row["expires_at"] > now
                and row["action_type"] in action_types
            ]
            matches.sort(key=lambda row: row["updated_at"], reverse=True)
            return matches[0] if matches else None
        if normalized.startswith("update ai_action_plans") and "set payload = $3::jsonb" in normalized:
            row = self.action_plans.get(args[0])
            if not row or row["workspace_id"] != args[1] or row["status"] != "pending":
                return None
            updated = dict(row)
            updated["payload"] = json.loads(args[2]) if isinstance(args[2], str) else args[2]
            updated["missing_details"] = json.loads(args[3]) if isinstance(args[3], str) else args[3]
            updated["preview_summary"] = args[4]
            updated["updated_at"] = datetime.now(timezone.utc)
            self.action_plans[args[0]] = updated
            return updated
        if normalized.startswith("update catalog_products") and "set unit" in normalized:
            product = self._find_product(args[0], args[1])
            if product:
                product["unit"] = args[2]
                self.unit_updates.append({"product_id": args[0], "unit": args[2]})
                return {"id": args[0]}
            return None
        if normalized.startswith("update catalog_inventory"):
            self.inventory_updates.append({"product_id": args[1], "deleted": True})
            return {"id": uuid4()}
        if normalized.startswith("update catalog_prices"):
            self.price_updates.append({"product_id": args[1], "deleted": True})
            return {"id": uuid4()}
        return await super().fetchrow(query, *args)

    async def fetchval(self, query, *args):
        normalized = " ".join(query.lower().split())
        if "from catalog_products" in normalized:
            return len([product for product in self.existing_products if product["workspace_id"] == args[0]])
        return 0

    def _find_product(self, product_id, workspace_id):
        for product in self.existing_products:
            if product["id"] == product_id and product["workspace_id"] == workspace_id:
                return product
        return None


def test_update_product_stock_command_returns_action_preview():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    response = post_chat(connection, "Update Chicken stock to 50 kg")

    clear_overrides()
    assert response.status_code == 200
    preview = response.json()["action_preview"]
    assert preview["action_type"] == "update_product_stock"
    assert preview["permission_key"] == "products_stock"
    assert preview["permission_action"] == "manage"
    assert preview["payload"]["product_name"] == "Chicken"
    assert preview["payload"]["stock_quantity"] == "50"
    assert preview["payload"]["unit"] == "Kg"
    assert connection.products == []


def test_update_product_price_command_returns_action_preview():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    response = post_chat(connection, "Set black-wings2 price to 35000")

    clear_overrides()
    assert response.status_code == 200
    preview = response.json()["action_preview"]
    assert preview["action_type"] == "update_product_price"
    assert preview["payload"]["product_name"] == "black-wings2"
    assert preview["payload"]["price"] == "35000"
    assert connection.product_prices == []


def test_missing_stock_quantity_asks_for_detail_without_execution():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    response = post_chat(connection, "Update Chicken stock")

    clear_overrides()
    assert response.status_code == 200
    assert "stock quantity" in response.json()["message"]
    assert response.json()["action_preview"] is None
    assert connection.product_inventory == []


def test_missing_price_asks_for_detail_without_execution():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    response = post_chat(connection, "black-wings2 price change karo")

    clear_overrides()
    assert response.status_code == 200
    assert "price" in response.json()["message"]
    assert response.json()["action_preview"] is None
    assert connection.product_prices == []


def test_confirm_update_product_stock_updates_existing_product():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    product = connection.add_existing_product("black-wings2")
    create_response = post_chat(connection, "Update black-wings2 stock to 2 Piece")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Product stock updated successfully."
    assert response.json()["status"] == "executed"
    assert connection.unit_updates == [{"product_id": product["id"], "unit": "Piece"}]
    assert str(connection.product_inventory[-1]["quantity_on_hand"]) == "2"
    assert connection.action_history[-1]["result"]["action"] == "stock_updated"


def test_confirm_update_product_price_updates_existing_product():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    product = connection.add_existing_product("black-wings2")
    create_response = post_chat(connection, "Update black-wings2 price to 35000")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Product price updated successfully."
    assert response.json()["status"] == "executed"
    assert connection.product_prices[-1]["product_id"] == product["id"]
    assert connection.product_prices[-1]["amount_minor"] == 3500000
    assert connection.action_history[-1]["result"]["action"] == "price_updated"


def test_product_not_found_returns_safe_error_and_no_update():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    create_response = post_chat(connection, "Update Missing Product price to 35000")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert response.json()["message"] == "I could not find this product. Please check the product name."
    assert connection.product_prices == []


def test_ambiguous_product_match_returns_safe_error_and_no_update():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    connection.add_existing_product("Chicken Breast")
    connection.add_existing_product("Chicken Wings")
    create_response = post_chat(connection, "Update Chicken price to 230")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert response.json()["message"] == "Multiple products match this name. Please be more specific."
    assert connection.product_prices == []


def test_permission_denied_prevents_planning_and_update():
    clear_overrides()
    connection = ProductUpdateFakeConnection(
        permission_row={
            "role": "staff",
            "status": "active",
            "permissions": {
                "ask_ai": {"view": True, "manage": False},
                "products_stock": {"view": True, "manage": False},
            },
        }
    )

    response = post_chat(connection, "Update Chicken price to 230")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "You do not have permission to do this. Ask the business owner to update your access."
    assert response.json()["action_preview"] is None
    assert connection.action_plans == {}


def test_confirm_rechecks_products_stock_manage():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    connection.add_existing_product("Chicken")
    create_response = post_chat(connection, "Update Chicken stock to 50 kg")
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
    assert connection.product_inventory == []
    assert connection.action_plans[next(iter(connection.action_plans))]["status"] == "pending"


def test_duplicate_confirm_does_not_update_twice():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    connection.add_existing_product("Chicken")
    create_response = post_chat(connection, "Update Chicken price to 230")
    action_plan_id = create_response.json()["action_preview"]["id"]

    first_response = confirm_action(connection, action_plan_id)
    second_response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert second_response.json()["message"] == "This action was already completed."
    assert len(connection.product_prices) == 1


def test_no_update_happens_during_chat_planning():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    connection.add_existing_product("Chicken")

    response = post_chat(connection, "Update Chicken price to 230")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "update_product_price"
    assert connection.product_prices == []
    assert connection.product_inventory == []


def test_multiturn_stock_update_merges_details():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    first = post_chat(connection, "Update Chicken stock")
    second = post_chat(connection, "50 kg")

    clear_overrides()
    assert first.json()["action_preview"] is None
    preview = second.json()["action_preview"]
    assert preview["action_type"] == "update_product_stock"
    assert preview["payload"]["product_name"] == "Chicken"
    assert preview["payload"]["stock_quantity"] == "50"
    assert preview["payload"]["unit"] == "Kg"


def test_multiturn_price_update_merges_details():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    first = post_chat(connection, "black-wings2 price change karo")
    second = post_chat(connection, "35000")

    clear_overrides()
    assert first.json()["action_preview"] is None
    preview = second.json()["action_preview"]
    assert preview["action_type"] == "update_product_price"
    assert preview["payload"]["product_name"] == "black-wings2"
    assert preview["payload"]["price"] == "35000"


def test_normal_add_product_still_works():
    clear_overrides()
    connection = ProductUpdateFakeConnection()

    response = post_chat(connection, "Add Chicken product, 45 kg, price 220")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "add_product"


def test_business_memory_read_question_still_works():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    response = post_chat(connection, "How many products do I have?")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"] is None
    assert "products" in response.json()["message"].lower()


def test_response_does_not_expose_raw_database_errors():
    clear_overrides()
    connection = ProductUpdateFakeConnection()
    connection.add_existing_product("Chicken")
    create_response = post_chat(connection, "Update Chicken price to 230")
    action_plan_id = create_response.json()["action_preview"]["id"]

    async def broken_fetch(query, *args):
        raise RuntimeError("database exploded with secret")

    connection.fetch = broken_fetch
    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    serialized = str(response.json()).lower()
    assert response.status_code == 200
    assert response.json()["message"] == "Could not complete this action. Please try again."
    assert "database exploded" not in serialized
    assert "secret" not in serialized
