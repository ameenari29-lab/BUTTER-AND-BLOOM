
import csv
import json
import re
from pathlib import Path
from datetime import datetime
from uuid import uuid4


# =====================================
# FILE PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_BASE_FILE = BASE_DIR / "knowledge_base" / "restaurant_info.json"
ORDERS_FILE = BASE_DIR / "data" / "orders.csv"


# =====================================
# LOAD RESTAURANT KNOWLEDGE BASE
# =====================================

with open(KNOWLEDGE_BASE_FILE, "r", encoding="utf-8") as file:
    restaurant_data = json.load(file)

MENU = restaurant_data["menu"]
DELIVERY = restaurant_data["delivery"]


# =====================================
# CREATE CSV FILE
# =====================================

ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True)

CSV_COLUMNS = [
    "order_id",
    "name",
    "email",
    "address",
    "items",
    "quantity",
    "total",
    "status",
    "created_at"
]

if not ORDERS_FILE.exists():
    with open(ORDERS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()


# =====================================
# HELPER FUNCTIONS
# =====================================

def get_menu_items():
    """Return all menu items with their prices."""

    all_items = {}

    for category in MENU.values():
        if not isinstance(category, dict):
            raise ValueError("Invalid menu category in knowledge base.")

        all_items.update(category)

    return all_items


def normalize_words(item_name):
    """Normalize words and handle common plurals."""

    words = re.findall(r"[a-z0-9]+", str(item_name).lower())

    normalized = []

    for word in words:
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"

        elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
            word = word[:-1]

        normalized.append(word)

    return normalized


def normalize_item_name(item_name):
    """Normalize a complete menu item name."""

    return "".join(normalize_words(item_name))


def find_menu_item(item_name, menu_items):
    """
    Find a menu item using exact, plural and safe partial matching.

    Examples:
    Butter -> Butter Croissant
    Butter Croissants -> Butter Croissant
    Cappuccino -> Cappuccino
    """

    if not isinstance(item_name, str) or not item_name.strip():
        return None

    input_words = normalize_words(item_name)

    if not input_words:
        return None

    normalized_input = "".join(input_words)

    # STEP 1: Exact matching
    for menu_name in menu_items:

        if normalize_item_name(menu_name) == normalized_input:
            return menu_name

    # STEP 2: Safe partial matching
    input_word_set = set(input_words)

    partial_matches = []

    for menu_name in menu_items:

        menu_words = set(normalize_words(menu_name))

        if input_word_set.issubset(menu_words):
            partial_matches.append(menu_name)

    # Return only one unique match
    if len(partial_matches) == 1:
        return partial_matches[0]

    # Never guess between multiple menu items
    return None


def find_delivery_charge(area):
    """Find delivery charge for a supported area."""

    if not isinstance(area, str) or not area.strip():
        raise ValueError("Please provide a valid delivery area.")

    for delivery_area, charge in DELIVERY["areas"].items():

        if delivery_area.strip().lower() == area.strip().lower():
            return charge

    raise ValueError("Sorry, delivery is not available in this area.")


def validate_email(email):
    """Validate customer email address."""

    if not isinstance(email, str):
        raise ValueError("Please enter a valid email address.")

    email = email.strip()

    pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

    if not re.fullmatch(pattern, email):
        raise ValueError("Please enter a valid email address.")


# =====================================
# CREATE CUSTOMER ORDER
# =====================================

def create_order(
    name,
    email,
    address,
    items,
    order_type,
    area="",
    confirmed=False
):
    """
    Calculate an order or save it after customer confirmation.

    Example:

    items = {
        "Butter Croissants": 2,
        "Cappuccino": 1
    }
    """

    # ---------------------------------
    # VALIDATE CUSTOMER INFORMATION
    # ---------------------------------

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Customer name is required.")

    validate_email(email)

    name = name.strip()
    email = email.strip()

    if not isinstance(address, str):
        raise ValueError("Please provide a valid address.")

    if not isinstance(items, dict) or not items:
        raise ValueError("Please select at least one menu item.")

    # ---------------------------------
    # VALIDATE ORDER TYPE
    # ---------------------------------

    if not isinstance(order_type, str):
        raise ValueError("Please select delivery or takeaway.")

    order_type = order_type.strip().lower()

    if order_type not in ["delivery", "takeaway"]:
        raise ValueError("Order type must be delivery or takeaway.")

    if order_type == "delivery" and not address.strip():
        raise ValueError("Delivery address is required.")

    # ---------------------------------
    # GET MENU ITEMS
    # ---------------------------------

    menu_items = get_menu_items()

    subtotal = 0
    clean_items = {}

    # ---------------------------------
    # MATCH ITEMS AND CALCULATE SUBTOTAL
    # ---------------------------------

    for item_name, quantity in items.items():

        matching_item = find_menu_item(item_name, menu_items)

        if matching_item is None:
            raise ValueError(
                f"'{item_name}' could not be matched to a unique menu item. "
                "Please provide the complete menu item name."
            )

        if (
            isinstance(quantity, bool)
            or not isinstance(quantity, int)
            or quantity <= 0
        ):
            raise ValueError(
                "Item quantity must be a positive whole number."
            )

        item_price = menu_items[matching_item]

        subtotal += item_price * quantity

        clean_items[matching_item] = (
            clean_items.get(matching_item, 0) + quantity
        )

    # ---------------------------------
    # CALCULATE DELIVERY CHARGES
    # ---------------------------------

    delivery_charge = 0

    if order_type == "delivery":

        minimum_order = DELIVERY["minimum_order"]

        if subtotal < minimum_order:
            raise ValueError(
                f"Minimum delivery order is Rs. {minimum_order}."
            )

        delivery_charge = find_delivery_charge(area)

    # ---------------------------------
    # CALCULATE FINAL TOTAL
    # ---------------------------------

    total = subtotal + delivery_charge

    # ---------------------------------
    # REQUIRE CUSTOMER CONFIRMATION
    # ---------------------------------

    if confirmed is not True:

        return {
            "status": "confirmation_required",
            "customer_name": name,
            "items": clean_items,
            "subtotal": subtotal,
            "delivery_charge": delivery_charge,
            "total": total,
            "message": (
                "Please review your order and confirm "
                "before placing it."
            )
        }

    # ---------------------------------
    # GENERATE UNIQUE ORDER ID
    # ---------------------------------

    order_id = str(uuid4())[:8].upper()

    created_at = datetime.now().isoformat(timespec="seconds")

    # ---------------------------------
    # PREPARE ORDER RECORD
    # ---------------------------------

    order_record = {
        "order_id": order_id,
        "name": name,
        "email": email,
        "address": address.strip(),
        "items": json.dumps(clean_items, ensure_ascii=False),
        "quantity": sum(clean_items.values()),
        "total": total,
        "status": "Confirmed",
        "created_at": created_at
    }

    # ---------------------------------
    # SAVE ORDER IN CSV
    # ---------------------------------

    with open(ORDERS_FILE, "a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)

        writer.writerow(order_record)

    # ---------------------------------
    # RETURN SUCCESS RESPONSE
    # ---------------------------------

    return {
        "status": "success",
        "order_id": order_id,
        "customer_name": name,
        "items": clean_items,
        "subtotal": subtotal,
        "delivery_charge": delivery_charge,
        "total": total,
        "order_status": "Confirmed",
        "message": "Your order has been placed successfully!"
    }
