"""Billing calculations. Pure functions: no FastAPI, no database, no floats.

All money is an integer number of paise (100 paise = Rs 1).
"""
from datetime import date

GST_THRESHOLD_PAISE = 750_000  # Rs 7,500 per night, after discount
LOW_GST_PCT = 5
HIGH_GST_PCT = 18
EXTRAS_GST_PCT = 5


def round_half_up(numerator: int, denominator: int) -> int:
    """Return numerator / denominator rounded half-up, using only integers.

    Works for numerator >= 0 and denominator > 0, which covers every bill.
    Example: round_half_up(5, 2) == 3
    """
    if numerator < 0 or denominator <= 0:
        raise ValueError("numerator must be >= 0 and denominator > 0")
    return (2 * numerator + denominator) // (2 * denominator)


def gst_rate_for(rate_paise: int, discount_pct: int) -> int:
    """GST % for the room, decided by the discounted rate of ONE night.

    Both sides are multiplied by 100 so the discounted rate is never rounded.
    """
    if rate_paise * (100 - discount_pct) <= GST_THRESHOLD_PAISE * 100:
        return LOW_GST_PCT
    return HIGH_GST_PCT


def calculate_bill(check_in: date, check_out: date, rate_paise: int,
                   discount_pct: int = 0, extras_paise: int = 0) -> dict:
    """Calculate every amount on a bill from already-validated values."""
    nights = (check_out - check_in).days
    room_charge = round_half_up(nights * rate_paise * (100 - discount_pct), 100)
    gst_pct = gst_rate_for(rate_paise, discount_pct)
    room_gst = round_half_up(room_charge * gst_pct, 100)
    extras_gst = round_half_up(extras_paise * EXTRAS_GST_PCT, 100)

    before_rounding = room_charge + room_gst + extras_paise + extras_gst
    total = round_half_up(before_rounding, 100) * 100  # nearest rupee

    return {
        "nights": nights,
        "room_charge_paise": room_charge,
        "gst_pct": gst_pct,
        "room_gst_paise": room_gst,
        "extras_paise": extras_paise,
        "extras_gst_paise": extras_gst,
        "amount_before_rounding_paise": before_rounding,
        "round_off_paise": total - before_rounding,
        "total_paise": total,
    }
