import pytest

from orders import Order
from state import apply_event


def test_pay_from_pending():
    assert apply_event("pending", "pay") == "paid"


def test_ship_requires_paid():
    with pytest.raises(ValueError):
        apply_event("pending", "ship")


def test_order_history():
    order = Order()
    order.apply("pay")
    assert order.history == [("pay", "paid")]
