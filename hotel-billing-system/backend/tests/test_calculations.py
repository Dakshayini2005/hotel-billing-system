"""The calculation module on its own. Expected values are worked out by hand."""
from datetime import date

import pytest

from core.calculations import calculate_bill, gst_rate_for, round_half_up


def bill(nights, rate, discount=0, extras=0):
    return calculate_bill(date(2026, 1, 1), date(2026, 1, 1 + nights), rate, discount, extras)


def test_room_charge():
    result = bill(nights=3, rate=450_000)
    assert result["nights"] == 3
    assert result["room_charge_paise"] == 1_350_000
    assert result["room_gst_paise"] == 67_500
    assert result["total_paise"] == 1_417_500


def test_discount():
    result = bill(nights=2, rate=450_000, discount=10, extras=50_000)
    assert result["room_charge_paise"] == 810_000
    assert result["room_gst_paise"] == 40_500
    assert result["extras_gst_paise"] == 2_500
    assert result["total_paise"] == 903_000


@pytest.mark.parametrize("numerator, denominator, expected", [
    (0, 100, 0), (149, 100, 1), (150, 100, 2), (250, 100, 3), (5, 2, 3),
])
def test_round_half_up(numerator, denominator, expected):
    assert round_half_up(numerator, denominator) == expected


def test_half_paisa_rounds_up_everywhere():
    assert bill(1, 999_999, discount=50)["room_charge_paise"] == 500_000  # 499999.5
    assert bill(1, 0, extras=10)["extras_gst_paise"] == 1                 # 0.5


def test_gst_at_threshold_is_5_percent():
    result = bill(1, 750_000)
    assert result["gst_pct"] == 5
    assert result["total_paise"] == 787_500


def test_gst_above_threshold_is_18_percent():
    result = bill(1, 750_100)
    assert result["gst_pct"] == 18
    assert result["room_gst_paise"] == 135_018
    assert result["amount_before_rounding_paise"] == 885_118
    assert result["total_paise"] == 885_100
    assert result["round_off_paise"] == -18


def test_threshold_uses_discounted_rate_of_one_night():
    assert gst_rate_for(1_000_000, 25) == 5   # exactly 7,500 after discount
    assert gst_rate_for(750_001, 0) == 18     # one paisa above
    assert bill(5, 500_000)["gst_pct"] == 5   # stay total is above 7,500, nightly is not


def test_final_half_rupee_rounds_up():
    result = bill(1, 1_000, extras=0)  # 1000 + 50 GST = 1050 paise
    assert result["total_paise"] == 1_100
    assert result["round_off_paise"] == 50


def test_all_amounts_are_integers():
    result = bill(3, 333_333, discount=7, extras=12_345)
    assert all(type(value) is int for value in result.values())
