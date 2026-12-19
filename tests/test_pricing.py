from decimal import Decimal

import pytest

from shop.pricing import add_gst, apply_discount, format_inr, order_total


def test_discount_reduces_price():
    assert apply_discount(Decimal("1000"), 10) == Decimal("900.00")


def test_zero_and_full_discount():
    assert apply_discount(Decimal("499.99"), 0) == Decimal("499.99")
    assert apply_discount(Decimal("499.99"), 100) == Decimal("0.00")


@pytest.mark.parametrize("percent", [-1, 101])
def test_discount_out_of_range_is_rejected(percent):
    with pytest.raises(ValueError):
        apply_discount(Decimal("100"), percent)


def test_gst_standard_rate():
    assert add_gst(Decimal("100")) == Decimal("118.00")


def test_gst_reduced_and_exempt():
    assert add_gst(Decimal("100"), "reduced") == Decimal("105.00")
    assert add_gst(Decimal("100"), "exempt") == Decimal("100.00")


def test_gst_unknown_category_is_rejected():
    with pytest.raises(ValueError):
        add_gst(Decimal("100"), "luxury")


def test_gst_rounds_half_up_to_paise():
    # 0.25 * 1.18 = 0.295, which must round up to 0.30
    assert add_gst(Decimal("0.25")) == Decimal("0.30")


def test_order_total_discount_before_gst():
    items = [(Decimal("250"), 2), (Decimal("100"), 5)]  # subtotal 1000
    assert order_total(items, discount_percent=10) == Decimal("1062.00")


def test_empty_order_is_zero():
    assert order_total([]) == Decimal("0.00")


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (Decimal("0"), "₹0.00"),
        (Decimal("999"), "₹999.00"),
        (Decimal("1000"), "₹1,000.00"),
        (Decimal("123456.789"), "₹1,23,456.79"),
        (Decimal("1234567.5"), "₹12,34,567.50"),
        (Decimal("-1500"), "-₹1,500.00"),
    ],
)
def test_format_inr_uses_indian_grouping(amount, expected):
    assert format_inr(amount) == expected
