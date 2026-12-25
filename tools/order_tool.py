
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
        all_items.update(category)

    return all_items


def normalize_item_name(item_name):
    """Normalize menu item names for flexible matching."""

    return re.sub(r"[^a-z0-9]", "", item_name.lower())


def find_delivery_charge(area):
    """Find delivery charge for a supported area."""

    for delivery_area, charge in DELIVERY["areas"].items():
        if delivery_area.lower() == area.strip().lower():
            return charge

    raise ValueError("Sorry, delivery is not available in this area.")


def validate_email(email):
    """Check whether email format is valid."""

    pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

    if not re.match(pattern, email):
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
    Create and save a customer order.

    items format:
    {
        "Cappuccino": 2,
        "Chocolate Brownie": 1
    }
    """

    # Validate customer information
    if not name.strip():
        raise ValueError("Customer name is required.")

    validate_email(email)

    if not isinstance(items, dict) or not items:
        raise ValueError("Please select at least one menu item.")

    # Validate order type
    order_type = order_type.strip().lower()

    if order_type not in ["delivery", "takeaway"]:
        raise ValueError("Order type must be delivery or takeaway.")

    if order_type == "delivery" and not address.strip():
        raise ValueError("Delivery address is required.")

    # Check menu and calculate subtotal
    menu_items = get_menu_items()

    subtotal = 0
    clean_items = {}

    for item_name, quantity in items.items():

        matching_item = next(
            (
                menu_name
                for menu_name in menu_items
                if normalize_item_name(menu_name)
                == normalize_item_name(item_name.strip())
            ),
            None
        )

        if matching_item is None:
            raise ValueError(f"{item_name} is not available on our menu.")

        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Item quantity must be a positive whole number.")

        item_price = menu_items[matching_item]
        subtotal += item_price * quantity

        clean_items[matching_item] = quantity

    # Calculate delivery charges
    delivery_charge = 0

    if order_type == "delivery":

        minimum_order = DELIVERY["minimum_order"]

        if subtotal < minimum_order:
            raise ValueError(
                f"Minimum delivery order is Rs. {minimum_order}."
            )

        delivery_charge = find_delivery_charge(area)

    # Calculate final total
    total = subtotal + delivery_charge

    # Require customer confirmation
    if not confirmed:
        return {
            "status": "confirmation_required",
            "items": clean_items,
            "subtotal": subtotal,
            "delivery_charge": delivery_charge,
            "total": total,
            "message": "Please confirm your order before placing it."
        }

    # Generate unique order ID
    order_id = str(uuid4())[:8].upper()

    created_at = datetime.now().isoformat(timespec="seconds")

    # Prepare order record
    order_record = {
        "order_id": order_id,
        "name": name.strip(),
        "email": email.strip(),
        "address": address.strip(),
        "items": json.dumps(clean_items),
        "quantity": sum(clean_items.values()),
        "total": total,
        "status": "Confirmed",
        "created_at": created_at
    }

    # Save order in CSV
    with open(ORDERS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writerow(order_record)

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
