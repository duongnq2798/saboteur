from shop import cart_total, discount, shipping


def test_discount_over_100():
    assert discount(200) == 180.0


def test_no_discount_at_100():
    assert discount(100) == 100


def test_free_shipping_from_50():
    assert shipping(50) == 0


def test_shipping_below_50():
    assert shipping(49.99) == 5


def test_cart_total():
    assert cart_total([30, 30]) == 60
