"""Validation of one booking row. Pure functions: no FastAPI, no database."""
import re
from datetime import date

REQUIRED_COLUMNS = [
    "booking_id", "property", "guest", "room_type", "check_in",
    "check_out", "rate_paise", "discount_pct", "extras_paise",
]

# Safety limit (Rs 10 crore) so that totals always fit in the database.
MAX_AMOUNT_PAISE = 10_000_000_000

DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
WHOLE_NUMBER_PATTERN = re.compile(r"[0-9]+")


def parse_date(text: str):
    """Return a date for a real YYYY-MM-DD date, otherwise None."""
    if not DATE_PATTERN.fullmatch(text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:  # e.g. 2026-02-30
        return None


def parse_whole_number(text: str, maximum: int):
    """Return an int between 0 and maximum, otherwise None.

    Signs, decimals, commas and exponents are all rejected.
    """
    if not WHOLE_NUMBER_PATTERN.fullmatch(text):
        return None
    digits = text.lstrip("0") or "0"
    if len(digits) > len(str(maximum)):
        return None
    value = int(digits)
    return value if value <= maximum else None


def clean_row(row: dict) -> dict:
    """Trim every value and upper-case the property code."""
    cleaned = {name: str(row.get(name) or "").strip() for name in REQUIRED_COLUMNS}
    cleaned["property"] = cleaned["property"].upper()
    return cleaned


def validate_stay(row: dict):
    """Check one row.

    Returns (stay, errors). If errors is not empty, stay is None.
    Duplicate booking IDs depend on other rows, so billing_service checks them.
    """
    values = clean_row(row)
    errors = []

    if not values["booking_id"]:
        errors.append("Booking ID is missing")

    check_in = parse_date(values["check_in"])
    check_out = parse_date(values["check_out"])
    if check_in is None:
        errors.append("check_in is not a real YYYY-MM-DD date")
    if check_out is None:
        errors.append("check_out is not a real YYYY-MM-DD date")
    if check_in and check_out and check_out <= check_in:
        errors.append("check_out must be after check_in")

    rate = parse_whole_number(values["rate_paise"], MAX_AMOUNT_PAISE)
    if rate is None:
        errors.append(f"rate_paise must be a whole number from 0 to {MAX_AMOUNT_PAISE}")

    discount = parse_whole_number(values["discount_pct"] or "0", 100)
    if discount is None:
        errors.append("discount_pct must be a whole number from 0 to 100")

    extras = parse_whole_number(values["extras_paise"] or "0", MAX_AMOUNT_PAISE)
    if extras is None:
        errors.append(f"extras_paise must be a whole number from 0 to {MAX_AMOUNT_PAISE}")

    if errors:
        return None, errors

    stay = {
        "booking_id": values["booking_id"],
        "property": values["property"],
        "guest": values["guest"],
        "room_type": values["room_type"],
        "check_in": check_in,
        "check_out": check_out,
        "rate_paise": rate,
        "discount_pct": discount,
        "extras_paise": extras,
    }
    return stay, []
