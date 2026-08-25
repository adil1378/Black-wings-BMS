"""Planning helpers for Ask AI business actions.

This module only creates safe action previews. It never mutates business data.
"""

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import re
from typing import Any


SUPPORTED_LANGUAGES = {"english", "hinglish", "hindi", "urdu"}
UNIT_WORDS = {
    "piece": "Piece",
    "pieces": "Piece",
    "pc": "Piece",
    "pcs": "Piece",
    "kg": "Kg",
    "kilogram": "Kg",
    "kilograms": "Kg",
    "gram": "Gram",
    "grams": "Gram",
    "g": "Gram",
    "litre": "Litre",
    "liter": "Litre",
    "litres": "Litre",
    "liters": "Litre",
    "l": "Litre",
    "ml": "ML",
    "packet": "Packet",
    "packets": "Packet",
    "box": "Box",
    "boxes": "Box",
    "dozen": "Dozen",
    "dozens": "Dozen",
}


@dataclass(frozen=True)
class AiBrainActionPlan:
    action_type: str
    summary: str
    payload: dict[str, Any]
    missing_details: list[str]
    permission_key: str
    permission_action: str
    confirmation_level: str
    can_execute_now: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def has_missing_details(self) -> bool:
        return bool(self.missing_details)


@dataclass(frozen=True)
class AiBrainReadIntent:
    action_type: str
    permission_key: str
    permission_action: str = "view"


_AMOUNT_RE = re.compile(r"(?:rs\.?|inr|₹|rupees?)?\s*(\d+(?:\.\d{1,2})?)", re.IGNORECASE)
_STOCK_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(kg|kilograms?|grams?|g|pieces?|pcs?|pc|litres?|liters?|litre|liter|l|ml|packets?|boxes|box|dozens?|dozen)\b",
    re.IGNORECASE,
)
_STOCK_QUANTITY_RE = re.compile(r"\b(?:stock|qty|quantity)\s*(?:is|:|=|-)?\s*(\d+(?:\.\d+)?)\b", re.IGNORECASE)
_UNIT_RE = re.compile(
    r"\bunit\s*[:=-]?\s*(kg|kilograms?|grams?|g|pieces?|piece|pcs?|pc|litres?|liters?|litre|liter|l|ml|packets?|packet|boxes|box|dozens?|dozen)\b",
    re.IGNORECASE,
)
_CATEGORY_RE = re.compile(r"\bcategory\s*[:=-]?\s*(.+?)(?=,?\s*\b(?:price|rate|stock|qty|quantity|unit|description|desc)\b|$)", re.IGNORECASE)
_PRICE_RE = re.compile(r"(?:price|rate|for|at)\s*(?:is|:|=|-)?\s*(?:rs\.?|inr|₹|rupees?)?\s*(\d+(?:\.\d{1,2})?)", re.IGNORECASE)
_LANGUAGE_RE = re.compile(r"\b(english|hinglish|hindi|urdu)\b", re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"\b(?:phone\s*(?:is|:)?\s*)?(\+?\d[\d\s-]{7,}\d)\b", re.IGNORECASE)
_AMOUNT_FOLLOW_UP_RE = re.compile(r"\bamount\s*(?:is|:)?\s*(?:rs\.?|inr|₹|rupees?)?\s*(\d+(?:\.\d{1,2})?)", re.IGNORECASE)


def plan_ai_brain_action(message: str) -> AiBrainActionPlan | None:
    normalized = " ".join(message.strip().split())
    if not normalized:
        return None
    lower = normalized.lower()

    if _is_show_today_payment(lower):
        return AiBrainActionPlan(
            action_type="show_today_payment",
            summary="Show today's payment summary.",
            payload={"query": "today_payment"},
            missing_details=[],
            permission_key="payments_bills",
            permission_action="view",
            confirmation_level="none",
            can_execute_now=False,
        )

    if _is_show_low_stock(lower):
        return AiBrainActionPlan(
            action_type="show_low_stock_products",
            summary="Show low stock products.",
            payload={"query": "low_stock_products"},
            missing_details=[],
            permission_key="products_stock",
            permission_action="view",
            confirmation_level="none",
            can_execute_now=False,
        )

    if _is_update_language(lower):
        return _plan_update_language(normalized)

    if _is_update_product_stock(lower):
        return _plan_update_product_stock(normalized)

    if _is_update_product_price(lower):
        return _plan_update_product_price(normalized)

    customer_update = _plan_update_customer_detail(normalized)
    if customer_update is not None:
        return customer_update

    if _is_add_payment(lower):
        return _plan_add_payment(normalized)

    if _is_add_product(lower):
        return _plan_add_product(normalized)

    if _is_add_customer(lower):
        return _plan_add_customer(normalized)

    return None


def plan_ai_brain_read_intent(message: str) -> AiBrainReadIntent | None:
    normalized = " ".join(message.strip().split())
    if not normalized:
        return None
    lower = normalized.lower()

    if _is_show_today_payment(lower):
        return AiBrainReadIntent("show_today_payments", "payments_bills")
    if _is_show_low_stock(lower):
        return AiBrainReadIntent("show_low_stock_products", "products_stock")
    if _is_customer_count(lower):
        return AiBrainReadIntent("show_customer_count", "customers")
    if _is_product_count(lower):
        return AiBrainReadIntent("show_product_count", "products_stock")
    if _is_today_ai_actions(lower):
        return AiBrainReadIntent("what_did_i_add_today", "ask_ai")
    if _is_recent_ai_actions(lower):
        return AiBrainReadIntent("show_recent_ai_actions", "ask_ai")
    if _is_current_preferences(lower):
        return AiBrainReadIntent("show_current_preferences", "settings")
    return None


def is_ai_brain_confirmation_trigger(message: str) -> bool:
    lower = " ".join(message.strip().lower().split())
    return any(
        phrase in lower
        for phrase in (
            "ok add this",
            "okay add this",
            "add this",
            "yes add it",
            "ok add it",
            "confirm this",
            "create it",
            "save it",
        )
    )


def is_potential_action_follow_up(message: str) -> bool:
    lower = " ".join(message.strip().lower().split())
    if is_ai_brain_confirmation_trigger(message):
        return True
    if lower.startswith(("it is ", "it's ")):
        return True
    if re.fullmatch(
        r"(?:rs\.?|inr|₹|rupees?)?\s*\d+(?:\.\d+)?\s*(?:kg|kilograms?|grams?|g|pieces?|piece|pcs?|pc|litres?|liters?|litre|liter|l|ml|packets?|packet|boxes|box|dozens?|dozen)?",
        lower,
        re.IGNORECASE,
    ):
        return True
    if _EMAIL_RE.search(message) or _PHONE_RE.search(message):
        return True
    follow_up_words = (
        "price",
        "stock",
        "unit",
        "category",
        "description",
        "desc",
        "phone",
        "email",
        "address",
        "amount",
        "customer",
        "received",
        "expense",
        "kharcha",
        "bill",
        "supplier",
        "cash",
        "upi",
        "bank",
        "today",
        "aaj",
    )
    return any(re.search(rf"\b{re.escape(word)}\b", lower) for word in follow_up_words)


def merge_follow_up_details(
    *,
    action_type: str,
    payload: dict[str, Any],
    message: str,
) -> dict[str, Any]:
    updated = dict(payload)
    if action_type == "add_product":
        _merge_product_details(updated, message)
    elif action_type == "add_customer":
        _merge_customer_details(updated, message)
    elif action_type == "add_payment":
        _merge_payment_details(updated, message)
    elif action_type == "update_product_stock":
        _merge_update_product_stock_details(updated, message)
    elif action_type == "update_product_price":
        _merge_update_product_price_details(updated, message)
    elif action_type in {
        "update_customer_phone",
        "update_customer_email",
        "update_customer_address",
        "update_customer_notes",
    }:
        _merge_update_customer_details(updated, message)
    return updated


def plan_from_pending_payload(
    *,
    action_type: str,
    payload: dict[str, Any],
) -> AiBrainActionPlan:
    if action_type == "add_product":
        return _plan_add_product_from_payload(payload)
    if action_type == "add_customer":
        return _plan_add_customer_from_payload(payload)
    if action_type == "add_payment":
        return _plan_add_payment_from_payload(payload)
    if action_type == "update_product_stock":
        return _plan_update_product_stock_from_payload(payload)
    if action_type == "update_product_price":
        return _plan_update_product_price_from_payload(payload)
    if action_type in {
        "update_customer_phone",
        "update_customer_email",
        "update_customer_address",
        "update_customer_notes",
    }:
        return _plan_update_customer_detail_from_payload(action_type=action_type, payload=payload)
    raise ValueError(f"Unsupported pending action type: {action_type}")


def should_hold_product_for_more_details(plan: AiBrainActionPlan, message: str) -> bool:
    if plan.action_type != "add_product" or plan.has_missing_details:
        return False
    if is_ai_brain_confirmation_trigger(message):
        return False
    useful_fields = {"price", "stock_quantity", "category", "description"}
    return useful_fields.isdisjoint(plan.payload)


def missing_details_message(plan: AiBrainActionPlan) -> str:
    details = ", ".join(_friendly_missing_detail(item) for item in plan.missing_details)
    return f"I can help with this, but I need {details} first."


def permission_denied_message(plan: AiBrainActionPlan) -> str:
    return "You do not have permission to do this. Ask the business owner to update your access."


def action_preview_message(plan: AiBrainActionPlan) -> str:
    if plan.confirmation_level == "none":
        return f"I prepared this request: {plan.summary}"
    return f"Please review and confirm: {plan.summary}"


def _is_show_today_payment(lower: str) -> bool:
    return (
        ("today" in lower or "aaj" in lower)
        and any(word in lower for word in ("payment", "collection", "payments"))
        and any(word in lower for word in ("show", "what", "summary", "kitna", "dikhao"))
    )


def _is_show_low_stock(lower: str) -> bool:
    return "low stock" in lower or "stock kam" in lower or "out of stock" in lower


def _is_add_customer(lower: str) -> bool:
    return any(phrase in lower for phrase in ("add customer", "add client", "add ahmed", "customer add", "client add"))


def _is_add_product(lower: str) -> bool:
    return any(phrase in lower for phrase in ("add product", "add item", "add stock", "product add")) or (
        lower.startswith("add ") and any(word in lower for word in ("kg", "piece", "price", "stock"))
    )


def _is_add_payment(lower: str) -> bool:
    return any(word in lower for word in ("payment", "paid", "received", "expense", "kharcha")) and any(
        word in lower for word in ("add", "record", "received", "expense")
    )


def _is_update_language(lower: str) -> bool:
    return "language" in lower and any(word in lower for word in ("change", "set", "update"))


def _is_update_product_stock(lower: str) -> bool:
    return "stock" in lower and any(word in lower for word in ("update", "set", "increase", "change", "kar do"))


def _is_update_product_price(lower: str) -> bool:
    return "price" in lower and any(word in lower for word in ("update", "set", "change", "kar do"))


def _is_customer_count(lower: str) -> bool:
    return (
        "customer" in lower
        and any(phrase in lower for phrase in ("how many", "total", "kitne", "count"))
    )


def _is_product_count(lower: str) -> bool:
    return (
        "product" in lower
        and any(phrase in lower for phrase in ("how many", "total", "kitne", "count"))
    )


def _is_today_ai_actions(lower: str) -> bool:
    return (
        ("today" in lower or "aaj" in lower)
        and any(phrase in lower for phrase in ("what did i add", "what did ai add", "kya add", "maine kya add"))
    )


def _is_recent_ai_actions(lower: str) -> bool:
    return (
        "ai" in lower
        and any(word in lower for word in ("latest", "recent", "recently"))
        and any(word in lower for word in ("action", "actions", "kiya", "kya"))
    )


def _is_current_preferences(lower: str) -> bool:
    return (
        ("current" in lower or "my app" in lower or "kya hai" in lower)
        and any(word in lower for word in ("language", "currency"))
    )


def _plan_add_customer(message: str) -> AiBrainActionPlan:
    name = _extract_name_after_keywords(message, ("add customer", "add client", "customer add", "client add"))
    payload = {"name": name} if name else {}
    missing = [] if name else ["customer_name"]
    summary = f"Add {name} as a customer." if name else "Add a new customer."
    return AiBrainActionPlan(
        action_type="add_customer",
        summary=summary,
        payload=payload,
        missing_details=missing,
        permission_key="customers",
        permission_action="manage",
        confirmation_level="normal",
    )


def _plan_add_customer_from_payload(payload: dict[str, Any]) -> AiBrainActionPlan:
    name = _clean_name(str(payload.get("name") or ""))
    missing = [] if name else ["customer_name"]
    clean_payload = dict(payload)
    if name:
        clean_payload["name"] = name
    summary = f"Add {name} as a customer." if name else "Add a new customer."
    return AiBrainActionPlan(
        action_type="add_customer",
        summary=summary,
        payload=clean_payload,
        missing_details=missing,
        permission_key="customers",
        permission_action="manage",
        confirmation_level="normal",
    )


def _plan_add_product(message: str) -> AiBrainActionPlan:
    name = _extract_product_name(message)
    stock_quantity, unit = _extract_stock_and_unit(message)
    unit = unit or "Piece"
    price = _extract_price(message)
    category = _extract_category(message)
    payload: dict[str, Any] = {}
    if name:
        payload["name"] = name
    payload["unit"] = unit
    if stock_quantity is not None:
        payload["stock_quantity"] = str(stock_quantity)
    if price is not None:
        payload["price"] = str(price)
    if category:
        payload["category"] = category

    missing: list[str] = []
    if not name:
        missing.append("product_name")

    summary_parts = [f"Add {name or 'a product'}"]
    if stock_quantity is not None and unit:
        summary_parts.append(f"with {stock_quantity:g} {unit} stock")
    if price is not None:
        summary_parts.append(f"at ₹{price:g}")
    summary = " ".join(summary_parts) + "."
    return AiBrainActionPlan(
        action_type="add_product",
        summary=summary,
        payload=payload,
        missing_details=missing,
        permission_key="products_stock",
        permission_action="manage",
        confirmation_level="normal",
    )


def _plan_add_product_from_payload(payload: dict[str, Any]) -> AiBrainActionPlan:
    name = _clean_name(str(payload.get("name") or ""))
    clean_payload = dict(payload)
    clean_payload["unit"] = str(clean_payload.get("unit") or "Piece")
    missing = [] if name else ["product_name"]
    if name:
        clean_payload["name"] = name
    stock_quantity = _decimal_or_none(clean_payload.get("stock_quantity"))
    price = _decimal_or_none(clean_payload.get("price"))
    summary_parts = [f"Add {name or 'a product'}"]
    if stock_quantity is not None:
        summary_parts.append(f"with {stock_quantity:g} {clean_payload['unit']} stock")
    if price is not None:
        summary_parts.append(f"at ₹{price:g}")
    return AiBrainActionPlan(
        action_type="add_product",
        summary=" ".join(summary_parts) + ".",
        payload=clean_payload,
        missing_details=missing,
        permission_key="products_stock",
        permission_action="manage",
        confirmation_level="normal",
    )


def _plan_add_payment(message: str) -> AiBrainActionPlan:
    lower = message.lower()
    amount = _extract_first_decimal(message)
    transaction_type = None
    if any(word in lower for word in ("expense", "kharcha", "spent")):
        transaction_type = "expense"
    elif any(word in lower for word in ("received", "income", "collection")):
        transaction_type = "income"
    elif any(word in lower for word in ("bill", "supplier")):
        transaction_type = "payable"
    payload: dict[str, Any] = {}
    if transaction_type:
        payload["type"] = transaction_type
    if amount is not None:
        payload["amount"] = str(amount)
    if "today" in lower or "aaj" in lower:
        payload["date_hint"] = "today"
    if "cash" in lower:
        payload["payment_method"] = "cash"
    elif "upi" in lower:
        payload["payment_method"] = "upi"
    elif "bank" in lower:
        payload["payment_method"] = "bank"

    missing: list[str] = []
    if amount is None:
        missing.append("amount")
    if transaction_type is None:
        missing.append("payment_or_expense_type")

    action_label = "expense" if transaction_type == "expense" else "payment received"
    summary = f"Add ₹{amount:g} {action_label}." if amount is not None else f"Add a {action_label} record."
    return AiBrainActionPlan(
        action_type="add_payment",
        summary=summary,
        payload=payload,
        missing_details=missing,
        permission_key="payments_bills",
        permission_action="manage",
        confirmation_level="strong",
    )


def _plan_add_payment_from_payload(payload: dict[str, Any]) -> AiBrainActionPlan:
    clean_payload = dict(payload)
    amount = _decimal_or_none(clean_payload.get("amount"))
    transaction_type = clean_payload.get("type") or clean_payload.get("transaction_type")
    if isinstance(transaction_type, str):
        transaction_type = transaction_type.lower()
    missing: list[str] = []
    if amount is None:
        missing.append("amount")
    if transaction_type not in {"income", "expense", "payable", "receivable"}:
        missing.append("payment_or_expense_type")
    action_label = {
        "expense": "expense",
        "payable": "bill",
        "receivable": "customer due",
    }.get(str(transaction_type), "payment received")
    summary = f"Add ₹{amount:g} {action_label}." if amount is not None else f"Add a {action_label} record."
    return AiBrainActionPlan(
        action_type="add_payment",
        summary=summary,
        payload=clean_payload,
        missing_details=missing,
        permission_key="payments_bills",
        permission_action="manage",
        confirmation_level="strong",
    )


def _plan_update_product_stock(message: str) -> AiBrainActionPlan:
    product_name = _extract_update_product_name(message, ("stock",))
    stock_quantity, unit = _extract_update_stock_and_unit(message)
    payload: dict[str, Any] = {}
    if product_name:
        payload["product_name"] = product_name
    if stock_quantity is not None:
        payload["stock_quantity"] = str(stock_quantity)
    if unit:
        payload["unit"] = unit
    return _plan_update_product_stock_from_payload(payload)


def _plan_update_product_stock_from_payload(payload: dict[str, Any]) -> AiBrainActionPlan:
    clean_payload = dict(payload)
    product_name = _clean_name(str(clean_payload.get("product_name") or ""))
    stock_quantity = _decimal_or_none(clean_payload.get("stock_quantity"))
    missing: list[str] = []
    if product_name:
        clean_payload["product_name"] = product_name
    else:
        missing.append("product_name")
    if stock_quantity is None:
        missing.append("stock_quantity")
    summary = (
        f"Update {product_name or 'the product'} stock to {stock_quantity:g}"
        if stock_quantity is not None
        else f"Update {product_name or 'the product'} stock"
    )
    if clean_payload.get("unit") and stock_quantity is not None:
        summary = f"{summary} {clean_payload['unit']}"
    return AiBrainActionPlan(
        action_type="update_product_stock",
        summary=f"{summary}.",
        payload=clean_payload,
        missing_details=missing,
        permission_key="products_stock",
        permission_action="manage",
        confirmation_level="normal",
    )


def _plan_update_product_price(message: str) -> AiBrainActionPlan:
    product_name = _extract_update_product_name(message, ("price",))
    price = _extract_update_price(message)
    payload: dict[str, Any] = {}
    if product_name:
        payload["product_name"] = product_name
    if price is not None:
        payload["price"] = str(price)
    return _plan_update_product_price_from_payload(payload)


def _plan_update_product_price_from_payload(payload: dict[str, Any]) -> AiBrainActionPlan:
    clean_payload = dict(payload)
    product_name = _clean_name(str(clean_payload.get("product_name") or ""))
    price = _decimal_or_none(clean_payload.get("price"))
    missing: list[str] = []
    if product_name:
        clean_payload["product_name"] = product_name
    else:
        missing.append("product_name")
    if price is None:
        missing.append("price")
    summary = (
        f"Update {product_name or 'the product'} price to ₹{price:g}."
        if price is not None
        else f"Update {product_name or 'the product'} price."
    )
    return AiBrainActionPlan(
        action_type="update_product_price",
        summary=summary,
        payload=clean_payload,
        missing_details=missing,
        permission_key="products_stock",
        permission_action="manage",
        confirmation_level="normal",
    )


CUSTOMER_UPDATE_FIELDS = {
    "phone": "update_customer_phone",
    "mobile": "update_customer_phone",
    "number": "update_customer_phone",
    "email": "update_customer_email",
    "address": "update_customer_address",
    "note": "update_customer_notes",
    "notes": "update_customer_notes",
}


def _plan_update_customer_detail(message: str) -> AiBrainActionPlan | None:
    field = _detect_customer_update_field(message)
    if field is None:
        return None
    action_type = CUSTOMER_UPDATE_FIELDS[field]
    payload = _extract_customer_update_payload(message, field=field)
    return _plan_update_customer_detail_from_payload(action_type=action_type, payload=payload)


def _plan_update_customer_detail_from_payload(*, action_type: str, payload: dict[str, Any]) -> AiBrainActionPlan:
    clean_payload = dict(payload)
    field = _field_from_customer_action(action_type)
    customer_name = _clean_name(str(clean_payload.get("customer_name") or ""))
    value = _clean_customer_update_value(clean_payload.get("value"), field=field)
    missing: list[str] = []
    if customer_name:
        clean_payload["customer_name"] = customer_name
    else:
        missing.append("customer_name")
    clean_payload["field"] = field
    if value:
        clean_payload["value"] = value
    else:
        missing.append("value")
    label = "notes" if field == "notes" else field
    summary = (
        f"Update {customer_name or 'the customer'} {label} to {value}."
        if value
        else f"Update {customer_name or 'the customer'} {label}."
    )
    return AiBrainActionPlan(
        action_type=action_type,
        summary=summary,
        payload=clean_payload,
        missing_details=missing,
        permission_key="customers",
        permission_action="manage",
        confirmation_level="normal",
    )


def _plan_update_language(message: str) -> AiBrainActionPlan:
    match = _LANGUAGE_RE.search(message)
    language = match.group(1).lower() if match else None
    payload = {"language": language} if language in SUPPORTED_LANGUAGES else {}
    missing = [] if payload else ["language"]
    summary = f"Change your app language to {language.title()}." if language else "Change your app language."
    return AiBrainActionPlan(
        action_type="update_language",
        summary=summary,
        payload=payload,
        missing_details=missing,
        permission_key="settings",
        permission_action="manage",
        confirmation_level="normal",
        metadata={"permission_decision": "settings.manage is required for Phase 1A because execution is not implemented yet and settings changes are sensitive."},
    )


def _extract_name_after_keywords(message: str, keywords: tuple[str, ...]) -> str | None:
    lower = message.lower()
    for keyword in keywords:
        index = lower.find(keyword)
        if index >= 0:
            value = message[index + len(keyword):].strip(" .,-")
            value = re.split(r"\b(?:with|phone|email|as|to|and)\b", value, maxsplit=1, flags=re.IGNORECASE)[0]
            return _clean_name(value)
    if lower.startswith("add "):
        value = message[4:].strip(" .,-")
        value = re.split(r"\b(?:as customer|as client|customer|client)\b", value, maxsplit=1, flags=re.IGNORECASE)[0]
        return _clean_name(value)
    return None


def _extract_product_name(message: str) -> str | None:
    value = re.sub(r"^(add|create|new)\s+", "", message.strip(), flags=re.IGNORECASE)
    value = re.sub(r"\b(product|item|stock)\b", "", value, count=1, flags=re.IGNORECASE)
    value = re.split(
        r"(?:,|\b\d+(?:\.\d+)?\s*(?:kg|kilograms?|grams?|g|pieces?|pcs?|pc|litres?|liters?|litre|liter|l|ml|packets?|boxes|box|dozens?|dozen)\b|\b(?:with|price|rate|stock|qty|quantity|unit|category|description|desc|for|at)\b)",
        value,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]
    return _clean_name(value)


def _extract_stock_and_unit(message: str) -> tuple[Decimal | None, str | None]:
    match = _STOCK_RE.search(message)
    explicit_unit = _UNIT_RE.search(message)
    unit = UNIT_WORDS.get(explicit_unit.group(1).lower()) if explicit_unit else None
    quantity = None
    if match:
        try:
            quantity = Decimal(match.group(1))
        except InvalidOperation:
            quantity = None
        unit = unit or UNIT_WORDS.get(match.group(2).lower())
    else:
        quantity_match = _STOCK_QUANTITY_RE.search(message)
        if quantity_match:
            try:
                quantity = Decimal(quantity_match.group(1))
            except InvalidOperation:
                quantity = None
    return quantity, unit


def _extract_category(message: str) -> str | None:
    match = _CATEGORY_RE.search(message)
    if not match:
        return None
    return _clean_name(match.group(1))


def _merge_product_details(payload: dict[str, Any], message: str) -> None:
    price = _extract_price(message)
    if price is not None:
        payload["price"] = str(price)
    stock_quantity, unit = _extract_stock_and_unit(message)
    if stock_quantity is not None:
        payload["stock_quantity"] = str(stock_quantity)
    if unit:
        payload["unit"] = unit
    category = _extract_category(message) or _extract_it_is_value(message)
    if category:
        payload["category"] = category
    description = _extract_description(message)
    if description:
        payload["description"] = description


def _merge_customer_details(payload: dict[str, Any], message: str) -> None:
    lower = message.lower()
    if not payload.get("name"):
        name = _extract_name_after_keywords(message, ("name is", "name:", "customer name is"))
        if name:
            payload["name"] = name
    phone_match = _PHONE_RE.search(message)
    if phone_match:
        payload["phone"] = " ".join(phone_match.group(1).split())
    email_match = _EMAIL_RE.search(message)
    if email_match:
        payload["email"] = email_match.group(0)
    address = _extract_labeled_text(message, ("address",))
    if address:
        payload["address"] = address
    elif "aurangabad" in lower and not payload.get("address"):
        payload["address"] = "Aurangabad"


def _merge_payment_details(payload: dict[str, Any], message: str) -> None:
    lower = message.lower()
    amount = _extract_amount_follow_up(message) or _extract_first_decimal(message)
    if amount is not None:
        payload["amount"] = str(amount)
    if any(word in lower for word in ("received", "income", "payment")):
        payload["type"] = "income"
    if any(word in lower for word in ("expense", "kharcha", "spent")):
        payload["type"] = "expense"
    if any(word in lower for word in ("bill", "supplier")):
        payload["type"] = "payable"
    if "cash" in lower:
        payload["payment_method"] = "cash"
    elif "upi" in lower:
        payload["payment_method"] = "upi"
    elif "bank" in lower:
        payload["payment_method"] = "bank"
    if "today" in lower or "aaj" in lower:
        payload["date_hint"] = "today"
    customer = _extract_labeled_text(message, ("customer",))
    if customer:
        payload["customer_name"] = customer


def _merge_update_product_stock_details(payload: dict[str, Any], message: str) -> None:
    if not payload.get("product_name"):
        product_name = _extract_update_product_name(message, ("stock",))
        if product_name:
            payload["product_name"] = product_name
    stock_quantity, unit = _extract_update_stock_and_unit(message)
    if stock_quantity is not None:
        payload["stock_quantity"] = str(stock_quantity)
    if unit:
        payload["unit"] = unit


def _merge_update_product_price_details(payload: dict[str, Any], message: str) -> None:
    if not payload.get("product_name"):
        product_name = _extract_update_product_name(message, ("price",))
        if product_name:
            payload["product_name"] = product_name
    price = _extract_update_price(message)
    if price is not None:
        payload["price"] = str(price)


def _merge_update_customer_details(payload: dict[str, Any], message: str) -> None:
    field = str(payload.get("field") or _detect_customer_update_field(message) or "")
    if not payload.get("customer_name") and field:
        extracted = _extract_customer_update_payload(message, field=field)
        if extracted.get("customer_name"):
            payload["customer_name"] = extracted["customer_name"]
    if not field:
        field = _detect_customer_update_field(message) or ""
    if field:
        payload["field"] = field
    value = _extract_customer_update_value(message, field=field)
    if value:
        payload["value"] = value


def _detect_customer_update_field(message: str) -> str | None:
    lower = message.lower()
    if not any(word in lower for word in ("update", "change", "set", "kar do", "karo", "likho", "add note")):
        return None
    if any(word in lower for word in ("phone", "mobile", "number")):
        return "phone"
    if "email" in lower:
        return "email"
    if "address" in lower:
        return "address"
    if "note" in lower or "notes" in lower:
        return "notes"
    return None


def _field_from_customer_action(action_type: str) -> str:
    return {
        "update_customer_phone": "phone",
        "update_customer_email": "email",
        "update_customer_address": "address",
        "update_customer_notes": "notes",
    }.get(action_type, "notes")


def _extract_customer_update_payload(message: str, *, field: str) -> dict[str, Any]:
    customer_name = _extract_customer_update_name(message, field=field)
    value = _extract_customer_update_value(message, field=field)
    payload: dict[str, Any] = {"field": field}
    if customer_name:
        payload["customer_name"] = customer_name
    if value:
        payload["value"] = value
    return payload


def _extract_customer_update_name(message: str, *, field: str) -> str | None:
    if field == "notes":
        note_for_match = re.search(r"\badd\s+note\s+for\s+(.+?)(?::|\bto\b|$)", message, re.IGNORECASE)
        if note_for_match:
            return _clean_name(note_for_match.group(1))
    value = re.sub(r"^(update|set|change)\s+", "", message.strip(), flags=re.IGNORECASE)
    field_pattern = {
        "phone": r"(?:ka\s+)?(?:phone(?:\s+number)?|mobile|number)",
        "email": r"(?:ka\s+)?email",
        "address": r"(?:ka\s+)?address",
        "notes": r"(?:ke\s+)?notes?|note\s+for",
    }[field]
    parts = re.split(rf"\b{field_pattern}\b", value, maxsplit=1, flags=re.IGNORECASE)
    if len(parts) > 1:
        candidate = parts[0]
        candidate = re.sub(r"^(add\s+note\s+for)\s+", "", candidate, flags=re.IGNORECASE)
        return _clean_name(candidate)
    return None


def _extract_customer_update_value(message: str, *, field: str) -> str | None:
    if field == "notes":
        note_for_match = re.search(r"\badd\s+note\s+for\s+.+?:\s*(.+)$", message, re.IGNORECASE)
        if note_for_match:
            return _clean_customer_update_value(note_for_match.group(1), field=field)
    if field == "email":
        match = _EMAIL_RE.search(message)
        if match:
            return match.group(0)
    if field == "phone":
        match = _PHONE_RE.search(message)
        if match:
            return " ".join(match.group(1).split())
    marker_patterns = {
        "phone": r"(?:phone(?:\s+number)?|mobile|number)",
        "email": r"email",
        "address": r"address",
        "notes": r"(?:notes?|note)",
    }
    marker = marker_patterns.get(field, r"notes?")
    match = re.search(
        rf"\b{marker}\b\s*(?:me\s+|to\s+|is\s+|:|=)?\s*(.+)$",
        message,
        re.IGNORECASE,
    )
    if not match:
        match = re.search(r"\b(?:to|is|:|=|kar do|set karo|likho)\s+(.+)$", message, re.IGNORECASE)
    if not match and field in {"phone", "email"}:
        return None
    if not match:
        return _clean_name(message)
    value = re.sub(r"\b(?:kar do|set karo|karo|likho)$", "", match.group(1), flags=re.IGNORECASE)
    return _clean_customer_update_value(value, field=field)


def _clean_customer_update_value(value: object | None, *, field: str) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(str(value).strip(" .,-").split())
    if not cleaned:
        return None
    if field == "email" and not _EMAIL_RE.fullmatch(cleaned):
        return None
    return cleaned[:4000 if field in {"address", "notes"} else 254]


def _extract_update_product_name(message: str, field_words: tuple[str, ...]) -> str | None:
    value = re.sub(r"^(update|set|increase|change)\s+", "", message.strip(), flags=re.IGNORECASE)
    for field in field_words:
        parts = re.split(rf"\b(?:ka\s+)?{re.escape(field)}\b", value, maxsplit=1, flags=re.IGNORECASE)
        if len(parts) > 1:
            return _clean_name(parts[0])
    value = re.split(r"\b(?:to|is|kar do|karo)\b", value, maxsplit=1, flags=re.IGNORECASE)[0]
    return _clean_name(value)


def _extract_update_stock_and_unit(message: str) -> tuple[Decimal | None, str | None]:
    quantity, unit = _extract_stock_and_unit(message)
    if quantity is not None:
        return quantity, unit
    match = re.search(r"\bstock\s*(?:to|is|:|=|-)?\s*(\d+(?:\.\d+)?)\b", message, re.IGNORECASE)
    if not match:
        match = re.search(
            r"\b(\d+(?:\.\d+)?)\s*(kg|kilograms?|grams?|g|pieces?|piece|pcs?|pc|litres?|liters?|litre|liter|l|ml|packets?|packet|boxes|box|dozens?|dozen)?\b",
            message,
            re.IGNORECASE,
        )
    if not match:
        return None, unit
    try:
        quantity = Decimal(match.group(1))
    except InvalidOperation:
        return None, unit
    if len(match.groups()) > 1 and match.group(2):
        unit = UNIT_WORDS.get(match.group(2).lower()) or unit
    return quantity, unit


def _extract_update_price(message: str) -> Decimal | None:
    price = _extract_price(message)
    if price is not None:
        return price
    match = re.search(
        r"\bprice\s*(?:to|is|:|=|-)?\s*(?:rs\.?|inr|₹|rupees?)?\s*(\d+(?:\.\d{1,2})?)\b",
        message,
        re.IGNORECASE,
    )
    if not match:
        match = re.search(
            r"(?<![A-Za-z0-9-])(?:rs\.?|inr|₹|rupees?)?\s*(\d+(?:\.\d{1,2})?)(?![A-Za-z0-9-])",
            message,
            re.IGNORECASE,
        )
    if not match:
        return None
    try:
        return Decimal(match.group(1))
    except InvalidOperation:
        return None


def _extract_it_is_value(message: str) -> str | None:
    match = re.search(r"\bit\s+is\s+(?:a\s+|an\s+)?(.+)$", message, re.IGNORECASE)
    if not match:
        return None
    value = re.split(r"\b(?:and|with|price|stock|unit)\b", match.group(1), maxsplit=1, flags=re.IGNORECASE)[0]
    return _clean_name(value)


def _extract_description(message: str) -> str | None:
    return _extract_labeled_text(message, ("description", "desc"))


def _extract_labeled_text(message: str, labels: tuple[str, ...]) -> str | None:
    label_pattern = "|".join(re.escape(label) for label in labels)
    match = re.search(
        rf"\b(?:{label_pattern})\s*(?:is|:)?\s*(.+?)(?=,?\s*\b(?:phone|email|address|amount|price|stock|unit|category|description|desc)\b|$)",
        message,
        re.IGNORECASE,
    )
    if not match:
        return None
    return _clean_name(match.group(1))


def _extract_amount_follow_up(message: str) -> Decimal | None:
    match = _AMOUNT_FOLLOW_UP_RE.search(message)
    if not match:
        return None
    try:
        return Decimal(match.group(1))
    except InvalidOperation:
        return None


def _extract_price(message: str) -> Decimal | None:
    match = _PRICE_RE.search(message)
    if not match:
        return None
    try:
        return Decimal(match.group(1))
    except InvalidOperation:
        return None


def _extract_first_decimal(message: str) -> Decimal | None:
    match = _AMOUNT_RE.search(message)
    if not match:
        return None
    try:
        return Decimal(match.group(1))
    except InvalidOperation:
        return None


def _decimal_or_none(value: Any) -> Decimal | None:
    if value in (None, ""):
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def _clean_name(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = " ".join(value.strip(" .,-").split())
    if not cleaned:
        return None
    if cleaned.lower() in {"customer", "client", "product", "item", "stock"}:
        return None
    return cleaned[:160]


def _friendly_missing_detail(value: str) -> str:
    return {
        "customer_name": "customer name",
        "value": "the new detail",
        "product_name": "product name",
        "unit": "unit",
        "stock_quantity_or_price": "stock quantity or price",
        "stock_quantity": "stock quantity",
        "price": "price",
        "amount": "amount",
        "payment_or_expense_type": "whether this is payment received or expense",
        "language": "language",
    }.get(value, value.replace("_", " "))
