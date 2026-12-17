"""Database tables. Every money column is an INTEGER number of paise."""
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Bill(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True)
    booking_id = Column(String, unique=True, nullable=False, index=True)
    property = Column(String, nullable=False, index=True)
    guest = Column(String, nullable=False)
    room_type = Column(String, nullable=False)
    check_in = Column(String, nullable=False)   # YYYY-MM-DD
    check_out = Column(String, nullable=False)  # YYYY-MM-DD
    rate_paise = Column(Integer, nullable=False)
    discount_pct = Column(Integer, nullable=False)
    nights = Column(Integer, nullable=False)
    room_charge_paise = Column(Integer, nullable=False)
    gst_pct = Column(Integer, nullable=False)
    room_gst_paise = Column(Integer, nullable=False)
    extras_paise = Column(Integer, nullable=False)
    extras_gst_paise = Column(Integer, nullable=False)
    amount_before_rounding_paise = Column(Integer, nullable=False)
    round_off_paise = Column(Integer, nullable=False)
    total_paise = Column(Integer, nullable=False)


class Reject(Base):
    __tablename__ = "rejects"

    id = Column(Integer, primary_key=True)
    source_file = Column(String, nullable=False)
    line_number = Column(Integer, nullable=False)
    booking_id = Column(String, nullable=False)
    reason = Column(String, nullable=False)
