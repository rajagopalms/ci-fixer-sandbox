import os

"""Price calculations for a small online shop.

Sample code for the CI fixer sandbox: small enough to read in a minute,
real enough that a broken change shows up as a failing test.
"""

from decimal import ROUND_HALF_UP, Decimal

GST_RATES = {
    "standard": Decimal("0.18"),
    "reduced": Decimal("0.05"),
    "exempt": Decimal("0"),
}


def to_money(value: Decimal) -> Decimal:
    """Round to paise (2 decimal places), halves rounded up."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def apply_discount(price: Decimal, percent: int) -> Decimal:
    """Price after a percentage discount. percent must be 0 to 100."""
    if not 0 <= percent <= 100:
        raise ValueError(f"discount must be between 0 and 100, got {percent}")
    return to_money(price * (100 - percent) / 100)


def add_gst(price: Decimal, category: str = "standard") -> Decimal:
    """Price including GST for the given category."""
    if category not in GST_RATES:
        raise ValueError(f"unknown GST category: {category}")
    return to_money(price * (1 + GST_RATES[category]))


def order_total(
    items: list[tuple[Decimal, int]],
    discount_percent: int = 0,
    category: str = "standard",
) -> Decimal:
    """Total for (unit_price, quantity) items: discount first, then GST."""
    subtotal = sum((price * qty for price, qty in items), Decimal("0"))
    return add_gst(apply_discount(subtotal, discount_percent), category)


def format_inr(amount: Decimal) -> str:
    """Indian digit grouping: 1234567.5 -> '₹12,34,567.50'."""
    amount = to_money(amount)
    sign = "-" if amount < 0 else ""
    rupees, paise = f"{abs(amount):.2f}".split(".")
    if len(rupees) > 3:
        head, tail = rupees[:-3], rupees[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        rupees = ",".join(groups) + "," + tail
    return f"{sign}₹{rupees}.{paise}"
