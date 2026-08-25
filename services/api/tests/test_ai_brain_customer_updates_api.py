from datetime import datetime, timezone
import json
from uuid import uuid4

from test_ai_brain_actions_api import clear_overrides, post_chat
from test_ai_brain_actions_execution_api import ExecutingFakeConnection, confirm_action


class CustomerUpdateFakeConnection(ExecutingFakeConnection):
    def __init__(self, *, permission_row=None):
        super().__init__(permission_row=permission_row)
        self.existing_customers = []
        self.customer_updates = []

    def add_existing_customer(self, name: str, *, workspace_id=None):
        customer = {
            "id": uuid4(),
            "workspace_id": workspace_id or self.workspace_id,
            "name": name,
            "phone": None,
            "email": None,
            "notes": None,
        }
        self.existing_customers.append(customer)
        return customer

    async def fetch(self, query, *args):
        normalized = " ".join(query.lower().split())
        if "from client_hub_clients" in normalized and "lower(name) = lower($2)" in normalized:
            return [
                {"id": customer["id"], "name": customer["name"]}
                for customer in self.existing_customers
                if customer["workspace_id"] == args[0] and customer["name"].lower() == str(args[1]).lower()
            ][:5]
        if "from client_hub_clients" in normalized and "name ilike" in normalized:
            needle = str(args[1]).lower()
            return [
                {"id": customer["id"], "name": customer["name"]}
                for customer in self.existing_customers
                if customer["workspace_id"] == args[0] and needle in customer["name"].lower()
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
        if normalized.startswith("update client_hub_clients") and "phone = case" in normalized:
            customer = self._find_customer(args[0], args[1])
            if not customer:
                return None
            if args[2]:
                customer["phone"] = args[3]
                field = "phone"
                value = args[3]
            elif args[4]:
                customer["email"] = args[5]
                field = "email"
                value = args[5]
            else:
                customer["notes"] = args[7]
                field = "notes"
                value = args[7]
            self.customer_updates.append({"customer_id": args[0], "field": field, "value": value})
            return {"id": args[0]}
        return await super().fetchrow(query, *args)

    async def fetchval(self, query, *args):
        normalized = " ".join(query.lower().split())
        if "from client_hub_clients" in normalized:
            return len([customer for customer in self.existing_customers if customer["workspace_id"] == args[0]])
        return 0

    def _find_customer(self, customer_id, workspace_id):
        for customer in self.existing_customers:
            if customer["id"] == customer_id and customer["workspace_id"] == workspace_id:
                return customer
        return None


def test_update_customer_phone_command_returns_action_preview():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Update Ahmed phone to 9876543210")

    clear_overrides()
    preview = response.json()["action_preview"]
    assert response.status_code == 200
    assert preview["action_type"] == "update_customer_phone"
    assert preview["permission_key"] == "customers"
    assert preview["permission_action"] == "manage"
    assert preview["payload"]["customer_name"] == "Ahmed"
    assert preview["payload"]["field"] == "phone"
    assert preview["payload"]["value"] == "9876543210"
    assert connection.customer_updates == []


def test_update_customer_email_command_returns_action_preview():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Update Ahmed email to test@example.com")

    clear_overrides()
    preview = response.json()["action_preview"]
    assert response.status_code == 200
    assert preview["action_type"] == "update_customer_email"
    assert preview["payload"]["customer_name"] == "Ahmed"
    assert preview["payload"]["value"] == "test@example.com"


def test_update_customer_address_command_returns_action_preview():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Update Ahmed address to Mill Corner Aurangabad")

    clear_overrides()
    preview = response.json()["action_preview"]
    assert response.status_code == 200
    assert preview["action_type"] == "update_customer_address"
    assert preview["payload"]["value"] == "Mill Corner Aurangabad"


def test_update_customer_notes_command_returns_action_preview():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Add note for Ahmed: pays monthly")

    clear_overrides()
    preview = response.json()["action_preview"]
    assert response.status_code == 200
    assert preview["action_type"] == "update_customer_notes"
    assert preview["payload"]["customer_name"] == "Ahmed"
    assert preview["payload"]["value"] == "pays monthly"


def test_missing_customer_name_asks_for_detail_without_execution():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Update phone to 9876543210")

    clear_overrides()
    assert response.status_code == 200
    assert "customer name" in response.json()["message"]
    assert response.json()["action_preview"] is None
    assert connection.customer_updates == []


def test_missing_update_value_asks_for_detail_without_execution():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Update Ahmed phone")

    clear_overrides()
    assert response.status_code == 200
    assert "new detail" in response.json()["message"]
    assert response.json()["action_preview"] is None
    assert connection.customer_updates == []


def test_confirm_update_customer_phone_updates_existing_customer():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    customer = connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed phone to 9876543210")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Customer phone updated successfully."
    assert customer["phone"] == "9876543210"
    assert connection.action_history[-1]["result"]["action"] == "customer_updated"
    assert connection.action_history[-1]["result"]["field"] == "phone"


def test_confirm_update_customer_email_updates_existing_customer():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    customer = connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed email to test@example.com")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Customer email updated successfully."
    assert customer["email"] == "test@example.com"


def test_confirm_update_customer_address_updates_existing_customer():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    customer = connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed address to Mill Corner Aurangabad")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Customer address updated successfully."
    assert customer["notes"] == "Mill Corner Aurangabad"


def test_confirm_update_customer_notes_updates_existing_customer():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    customer = connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed notes to VIP customer")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "Customer notes updated successfully."
    assert customer["notes"] == "VIP customer"


def test_customer_not_found_returns_safe_error_and_no_update():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    create_response = post_chat(connection, "Update Missing Customer phone to 9876543210")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert response.json()["message"] == "I could not find this customer. Please check the customer name."
    assert connection.customer_updates == []


def test_ambiguous_customer_match_returns_safe_error_and_no_update():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    connection.add_existing_customer("Ahmed Khan")
    connection.add_existing_customer("Ahmed Shaikh")
    create_response = post_chat(connection, "Update Ahmed phone to 9876543210")
    action_plan_id = create_response.json()["action_preview"]["id"]

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert response.json()["message"] == "Multiple customers match this name. Please be more specific."
    assert connection.customer_updates == []


def test_permission_denied_prevents_planning_and_update():
    clear_overrides()
    connection = CustomerUpdateFakeConnection(
        permission_row={
            "role": "staff",
            "status": "active",
            "permissions": {
                "ask_ai": {"view": True, "manage": False},
                "customers": {"view": True, "manage": False},
            },
        }
    )

    response = post_chat(connection, "Update Ahmed phone to 9876543210")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["message"] == "You do not have permission to do this. Ask the business owner to update your access."
    assert response.json()["action_preview"] is None
    assert connection.action_plans == {}


def test_confirm_rechecks_customers_manage():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed phone to 9876543210")
    action_plan_id = create_response.json()["action_preview"]["id"]
    connection.permission_row = {
        "role": "staff",
        "status": "active",
        "permissions": {
            "ask_ai": {"view": True, "manage": False},
            "customers": {"view": True, "manage": False},
        },
    }

    response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert response.status_code == 403
    assert connection.customer_updates == []
    assert connection.action_plans[next(iter(connection.action_plans))]["status"] == "pending"


def test_duplicate_confirm_does_not_update_twice():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed email to test@example.com")
    action_plan_id = create_response.json()["action_preview"]["id"]

    first_response = confirm_action(connection, action_plan_id)
    second_response = confirm_action(connection, action_plan_id)

    clear_overrides()
    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert second_response.json()["message"] == "This action was already completed."
    assert len(connection.customer_updates) == 1


def test_no_update_happens_during_chat_planning():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    connection.add_existing_customer("Ahmed")

    response = post_chat(connection, "Update Ahmed phone to 9876543210")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "update_customer_phone"
    assert connection.customer_updates == []


def test_multiturn_phone_update_merges_details():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    first = post_chat(connection, "Update Ahmed phone")
    second = post_chat(connection, "9876543210")

    clear_overrides()
    assert first.json()["action_preview"] is None
    preview = second.json()["action_preview"]
    assert preview["action_type"] == "update_customer_phone"
    assert preview["payload"]["customer_name"] == "Ahmed"
    assert preview["payload"]["value"] == "9876543210"


def test_multiturn_email_update_merges_details():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    first = post_chat(connection, "Ahmed ka email change karo")
    second = post_chat(connection, "test@example.com")

    clear_overrides()
    assert first.json()["action_preview"] is None
    preview = second.json()["action_preview"]
    assert preview["action_type"] == "update_customer_email"
    assert preview["payload"]["customer_name"] == "Ahmed"
    assert preview["payload"]["value"] == "test@example.com"


def test_normal_add_customer_still_works():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()

    response = post_chat(connection, "Add Ahmed as customer")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "add_customer"


def test_product_update_actions_still_work():
    from test_ai_brain_product_updates_api import ProductUpdateFakeConnection

    clear_overrides()
    connection = ProductUpdateFakeConnection()

    response = post_chat(connection, "Update Chicken stock to 50 kg")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"]["action_type"] == "update_product_stock"


def test_business_memory_read_question_still_works():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    response = post_chat(connection, "How many customers do I have?")

    clear_overrides()
    assert response.status_code == 200
    assert response.json()["action_preview"] is None
    assert "customers" in response.json()["message"].lower()


def test_response_does_not_expose_raw_database_errors():
    clear_overrides()
    connection = CustomerUpdateFakeConnection()
    connection.add_existing_customer("Ahmed")
    create_response = post_chat(connection, "Update Ahmed phone to 9876543210")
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
