
import csv
import re
from pathlib import Path
from datetime import datetime, date, time, timedelta
from uuid import uuid4


# =====================================
# FILE PATHS AND SETTINGS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent
RESERVATIONS_FILE = BASE_DIR / "data" / "reservations.csv"

TOTAL_TABLES = 8
MIN_PARTY_SIZE = 2
MAX_PARTY_SIZE = 4
RESERVATION_DURATION = 90

CSV_COLUMNS = [
    "reservation_id",
    "name",
    "email",
    "date",
    "start_time",
    "party_size",
    "table_no",
    "status"
]


# =====================================
# CREATE CSV FILE
# =====================================

RESERVATIONS_FILE.parent.mkdir(parents=True, exist_ok=True)

if not RESERVATIONS_FILE.exists() or RESERVATIONS_FILE.stat().st_size == 0:
    with open(RESERVATIONS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()


# =====================================
# VALIDATE EMAIL
# =====================================

def validate_email(email):
    pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

    if not isinstance(email, str) or not re.match(pattern, email.strip()):
        raise ValueError("Please enter a valid email address.")


# =====================================
# PARSE DATE AND TIME
# =====================================

def parse_booking_datetime(date_value, time_value):
    try:
        booking_date = datetime.strptime(
            str(date_value).strip(), "%Y-%m-%d"
        ).date()
    except ValueError:
        raise ValueError("Please enter the date in YYYY-MM-DD format.")

    parsed_time = None

    for time_format in ("%H:%M", "%I:%M %p", "%I:%M%p"):
        try:
            parsed_time = datetime.strptime(
                str(time_value).strip(), time_format
            ).time()
            break
        except ValueError:
            continue

    if parsed_time is None:
        raise ValueError("Please enter a valid time, such as 18:30 or 06:30 PM.")

    return booking_date, parsed_time


# =====================================
# GET RESTAURANT CLOSING TIME
# =====================================

def get_closing_datetime(booking_date):
    """
    Friday closing time: 11:00 PM.
    Other days closing time: 12:00 AM midnight.
    """

    if booking_date.weekday() == 4:
        return datetime.combine(booking_date, time(23, 0))

    return datetime.combine(
        booking_date + timedelta(days=1),
        time(0, 0)
    )


# =====================================
# GET EXISTING RESERVATIONS
# =====================================

def get_reservations():
    with open(RESERVATIONS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


# =====================================
# CHECK OPENING HOURS
# =====================================

def is_within_opening_hours(booking_date, start_time):
    booking_start = datetime.combine(booking_date, start_time)

    opening_time = datetime.combine(
        booking_date, time(9, 0)
    )

    closing_time = get_closing_datetime(booking_date)

    booking_end = booking_start + timedelta(
        minutes=RESERVATION_DURATION
    )

    return (
        booking_start >= opening_time
        and booking_end <= closing_time
    )


# =====================================
# FIND AVAILABLE TABLE
# =====================================

def find_available_table(date, start_time):
    """
    Find a free table for the requested date and time.

    Each reservation occupies a table for 90 minutes.
    """

    booking_date, parsed_time = parse_booking_datetime(
        date, start_time
    )

    requested_start = datetime.combine(
        booking_date, parsed_time
    )

    requested_end = requested_start + timedelta(
        minutes=RESERVATION_DURATION
    )

    reservations = get_reservations()

    for table_no in range(1, TOTAL_TABLES + 1):

        table_available = True

        for reservation in reservations:

            if reservation.get("status", "").lower() != "confirmed":
                continue

            if int(reservation["table_no"]) != table_no:
                continue

            existing_date, existing_time = parse_booking_datetime(
                reservation["date"],
                reservation["start_time"]
            )

            existing_start = datetime.combine(
                existing_date, existing_time
            )

            existing_end = existing_start + timedelta(
                minutes=RESERVATION_DURATION
            )

            # Check whether the two bookings overlap
            if (
                requested_start < existing_end
                and requested_end > existing_start
            ):
                table_available = False
                break

        if table_available:
            return table_no

    return None


# =====================================
# SUGGEST ALTERNATIVE TIMES
# =====================================

def suggest_alternative(date, start_time):
    """
    Suggest available times on the same date.
    """

    booking_date, parsed_time = parse_booking_datetime(
        date, start_time
    )

    requested_datetime = datetime.combine(
        booking_date, parsed_time
    )

    alternatives = []

    offsets = [30, -30, 60, -60, 90, -90, 120, -120]

    for offset in offsets:

        alternative_datetime = requested_datetime + timedelta(
            minutes=offset
        )

        if alternative_datetime.date() != booking_date:
            continue

        alternative_time = alternative_datetime.time()

        if alternative_datetime <= datetime.now():
            continue

        if not is_within_opening_hours(
            booking_date, alternative_time
        ):
            continue

        available_table = find_available_table(
            booking_date.isoformat(),
            alternative_time.strftime("%H:%M")
        )

        if available_table is not None:
            alternatives.append(
                alternative_time.strftime("%H:%M")
            )

        if len(alternatives) == 3:
            break

    return alternatives


# =====================================
# CREATE CUSTOMER RESERVATION
# =====================================

def create_reservation(
    name,
    email,
    date,
    start_time,
    party_size,
    confirmed=False
):
    """
    Check availability or confirm a reservation.

    Each booking lasts 90 minutes.
    A reservation is saved only after confirmation.
    """

    # Validate customer name
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Customer name is required.")

    # Validate email
    validate_email(email)

    # Validate date and time
    booking_date, parsed_time = parse_booking_datetime(
        date, start_time
    )

    booking_start = datetime.combine(
        booking_date, parsed_time
    )

    # Reject past reservations
    if booking_start <= datetime.now():
        raise ValueError("Reservations cannot be made in the past.")

    # Validate party size
    try:
        if isinstance(party_size, bool):
            raise ValueError

        party_size = int(party_size)

    except (ValueError, TypeError):
        raise ValueError("Party size must be a whole number.")

    if not MIN_PARTY_SIZE <= party_size <= MAX_PARTY_SIZE:
        raise ValueError(
            "Each table accommodates 2 to 4 guests."
        )

    # Validate opening hours
    if not is_within_opening_hours(
        booking_date, parsed_time
    ):
        raise ValueError(
            "The reservation must start after 9:00 AM "
            "and finish before the restaurant closes."
        )

    # Check table availability
    table_no = find_available_table(
        booking_date.isoformat(),
        parsed_time.strftime("%H:%M")
    )

    # If no table is available, suggest alternatives
    if table_no is None:

        alternatives = suggest_alternative(
            booking_date.isoformat(),
            parsed_time.strftime("%H:%M")
        )

        return {
            "success": False,
            "available": False,
            "message": "Sorry, no table is available at that time.",
            "alternative_times": alternatives
        }

    # Generate unique reservation ID
    reservation_id = str(uuid4())[:8].upper()

    # Ask for confirmation before saving
    if not confirmed:
        return {
            "success": True,
            "confirmed": False,
            "message": "Please confirm your reservation.",
            "reservation_id": reservation_id,
            "table_no": table_no,
            "date": booking_date.isoformat(),
            "start_time": parsed_time.strftime("%H:%M"),
            "party_size": party_size,
            "duration_minutes": RESERVATION_DURATION
        }

    # Prepare reservation record
    reservation = {
        "reservation_id": reservation_id,
        "name": name.strip(),
        "email": email.strip(),
        "date": booking_date.isoformat(),
        "start_time": parsed_time.strftime("%H:%M"),
        "party_size": party_size,
        "table_no": table_no,
        "status": "Confirmed"
    }

    # Save reservation in CSV
    with open(
        RESERVATIONS_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=CSV_COLUMNS
        )

        writer.writerow(reservation)

    # Return successful confirmation
    return {
        "success": True,
        "confirmed": True,
        "message": "Reservation successfully confirmed!",
        **reservation
    }
