import pytest

from core.validation import validate_stay
from services.billing_service import process_csv
from services.csv_service import CsvFileError

HEADER = "booking_id,property,guest,room_type,check_in,check_out,rate_paise,discount_pct,extras_paise"


def row(**changes):
    values = {
        "booking_id": "B1", "property": "mlr", "guest": "Asha", "room_type": "Deluxe",
        "check_in": "2026-01-10", "check_out": "2026-01-12",
        "rate_paise": "450000", "discount_pct": "0", "extras_paise": "0",
    }
    values.update(changes)
    return values


def csv_bytes(*lines):
    return "\n".join([HEADER, *lines]).encode()


def test_valid_row_is_cleaned():
    stay, errors = validate_stay(row(property="  mlr "))
    assert errors == []
    assert stay["property"] == "MLR"


def test_blank_discount_and_extras_mean_zero():
    stay, errors = validate_stay(row(discount_pct="", extras_paise="  "))
    assert errors == []
    assert stay["discount_pct"] == 0
    assert stay["extras_paise"] == 0


@pytest.mark.parametrize("value", ["2026-02-30", "10-01-2026", "2026/01/10", "20260110", ""])
def test_invalid_date(value):
    _, errors = validate_stay(row(check_in=value))
    assert any("check_in" in error for error in errors)


@pytest.mark.parametrize("check_out", ["2026-01-10", "2026-01-09"])
def test_check_out_must_be_after_check_in(check_out):
    _, errors = validate_stay(row(check_out=check_out))
    assert errors == ["check_out must be after check_in"]


@pytest.mark.parametrize("rate", ["", "-1", "100.5", "1e5", "4,500", "abc", "9" * 5000])
def test_invalid_rate(rate):
    stay, errors = validate_stay(row(rate_paise=rate))
    assert stay is None
    assert any("rate_paise" in error for error in errors)


@pytest.mark.parametrize("discount", ["-1", "101", "5.5"])
def test_invalid_discount(discount):
    _, errors = validate_stay(row(discount_pct=discount))
    assert any("discount_pct" in error for error in errors)


def test_missing_booking_id():
    _, errors = validate_stay(row(booking_id="  "))
    assert "Booking ID is missing" in errors


def test_duplicate_keeps_first_occurrence():
    bills, rejects = process_csv(csv_bytes(
        "B1,mlr,First,Std,2026-01-01,2026-01-02,100000,0,0",
        "B1,mlr,Second,Std,2026-01-01,2026-01-02,200000,0,0",
    ))
    assert [bill["guest"] for bill in bills] == ["First"]
    assert rejects[0]["line_number"] == 3
    assert "Duplicate" in rejects[0]["reason"]


def test_mixed_rows_do_not_stop_processing():
    bills, rejects = process_csv(csv_bytes(
        "B1,mlr,A,Std,2026-01-01,2026-01-02,100000,,",
        "B2,mlr,B,Std,bad,2026-01-02,100000,,",
        'B3,mlr,"stray quote,Std,2026-01-01,2026-01-02,100000,,',
        "B4,mlr,D,Std,2026-01-01,2026-01-02,1,000,,",
        "",
        "B5,mlr,E",
        "B6,mlr,F,Std,2026-01-01,2026-01-02,100000,,",
    ))
    assert [bill["booking_id"] for bill in bills] == ["B1", "B6"]
    assert [reject["line_number"] for reject in rejects] == [3, 4, 5, 7]


@pytest.mark.parametrize("data, message", [
    (b"", "empty"),
    (HEADER.encode(), "no booking rows"),
    (b"booking_id,property\n1,x", "Missing required columns"),
    (b"\xff\xfe\x00", "UTF-8"),
])
def test_unusable_files(data, message):
    with pytest.raises(CsvFileError, match=message):
        process_csv(data)
