
import csv
import uuid
from pathlib import Path
from datetime import datetime

# =====================================
# FILE SETUP
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

ORDERS_FILE = DATA_DIR / "orders.csv"
COMPLAINTS_FILE = DATA_DIR / "complaints.csv"

DATA_DIR.mkdir(exist_ok=True)

CSV_COLUMNS = [
    "complaint_id",
    "order_id",
    "description",
    "status",
    "created_at"
]

if not COMPLAINTS_FILE.exists():
    with open(COMPLAINTS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()


# =====================================
# VERIFY ORDER ID
# =====================================

def verify_order_id(order_id):

    if not ORDERS_FILE.exists():
        return False

    with open(ORDERS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for order in reader:
            if order.get("order_id") == order_id:
                return True

    return False


# =====================================
# REGISTER COMPLAINT
# =====================================

def register_complaint(order_id, description):

    order_id = order_id.strip()
    description = description.strip()

    if not order_id:
        return {
            "success": False,
            "message": "Order ID is required."
        }

    if not description:
        return {
            "success": False,
            "message": "Please describe your complaint."
        }

    if not verify_order_id(order_id):
        return {
            "success": False,
            "message": "Invalid Order ID. Complaint cannot be registered."
        }

    complaint_id = str(uuid.uuid4())[:8].upper()

    complaint = {
        "complaint_id": complaint_id,
        "order_id": order_id,
        "description": description,
        "status": "Pending",
        "created_at": datetime.now().isoformat(timespec="seconds")
    }

    with open(COMPLAINTS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writerow(complaint)

    return {
        "success": True,
        "message": "Your complaint has been registered successfully.",
        **complaint
    }
