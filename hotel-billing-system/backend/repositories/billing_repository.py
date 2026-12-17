"""All database reads and writes. No billing calculations here."""
from sqlalchemy import select

from database.models import Bill, Reject

BILL_FIELDS = [column.name for column in Bill.__table__.columns if column.name != "id"]
REJECT_FIELDS = ["source_file", "line_number", "booking_id", "reason"]


def to_dict(record, fields) -> dict:
    return {field: getattr(record, field) for field in fields}


def existing_booking_ids(session) -> set:
    return set(session.scalars(select(Bill.booking_id)))


def save_results(session, source_file: str, bills: list, rejects: list) -> None:
    """Save one upload in a single transaction: all of it or none of it."""
    session.add_all([Bill(**bill) for bill in bills])
    session.add_all([Reject(source_file=source_file, **reject) for reject in rejects])
    session.commit()


def list_bills(session, property_code=None, search=None) -> list:
    query = select(Bill).order_by(Bill.id)
    if property_code is not None:
        query = query.where(Bill.property == property_code)
    if search:
        query = query.where(Bill.booking_id.icontains(search, autoescape=True))
    return [to_dict(bill, BILL_FIELDS) for bill in session.scalars(query)]


def get_bill(session, booking_id: str):
    bill = session.scalar(select(Bill).where(Bill.booking_id == booking_id))
    return to_dict(bill, BILL_FIELDS) if bill else None


def list_rejects(session) -> list:
    query = select(Reject).order_by(Reject.id)
    return [to_dict(reject, REJECT_FIELDS) for reject in session.scalars(query)]
