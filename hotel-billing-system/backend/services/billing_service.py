"""The billing engine used by the CLI, the API and the tests."""
from core.calculations import calculate_bill
from core.validation import validate_stay
from services.csv_service import decode_csv, read_rows


def build_bill(stay: dict) -> dict:
    """Turn a validated stay into a complete bill."""
    amounts = calculate_bill(
        stay["check_in"], stay["check_out"], stay["rate_paise"],
        stay["discount_pct"], stay["extras_paise"],
    )
    return {
        "booking_id": stay["booking_id"],
        "property": stay["property"],
        "guest": stay["guest"],
        "room_type": stay["room_type"],
        "check_in": stay["check_in"].isoformat(),
        "check_out": stay["check_out"].isoformat(),
        "rate_paise": stay["rate_paise"],
        "discount_pct": stay["discount_pct"],
        **amounts,
    }


def process_csv(data: bytes, existing_ids=frozenset()):
    """Process a whole CSV file.

    existing_ids: booking IDs already billed by an earlier upload.
    Returns (bills, rejects). Raises CsvFileError if the file is unusable.
    """
    bills, rejects = [], []
    first_seen = {}  # booking_id -> line of its first occurrence in this file

    for line_number, row, problem in read_rows(decode_csv(data)):
        booking_id = (row.get("booking_id") or "").strip()
        stay, errors = None, []

        if problem:
            errors.append(problem)
        else:
            stay, errors = validate_stay(row)

        if booking_id:
            if booking_id in first_seen:
                errors.append(f"Duplicate booking ID (first seen on line {first_seen[booking_id]})")
            else:
                first_seen[booking_id] = line_number
                if booking_id in existing_ids:
                    errors.append("Booking ID already billed in an earlier upload")

        if errors:
            rejects.append({"line_number": line_number, "booking_id": booking_id,
                            "reason": "; ".join(errors)})
        else:
            bills.append(build_bill(stay))

    return bills, rejects
