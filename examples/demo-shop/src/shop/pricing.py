"""Prices for a small online shop."""


def discount(total):
    """10% off orders over 100."""
    if total > 100:
        return round(total * 0.9, 2)
    return total


def shipping(total):
    """Free shipping from 50; otherwise a flat 5."""
    return 0 if total >= 50 else 5


def cart_total(prices, member=False):
    """Sum of item prices after discount, plus shipping."""
    subtotal = sum(prices)
    after = discount(subtotal)
    return round(after + shipping(after), 2)
