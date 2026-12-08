import pytest

from orders import Order
from state import apply_event


def test_terminal_states_reject_everything():
    for state in ["shipped", "cancelled"]:
        for event in ["pay", "ship", "cancel"]:
            with pytest.raises(ValueError):
                apply_event(state, event)


def test_paid_rejects_pay_and_cancel():
    with pytest.raises(ValueError):
        apply_event("paid", "pay")
    with pytest.raises(ValueError):
        apply_event("paid", "cancel")


def test_unknown_event_rejected():
    with pytest.raises(ValueError):
        apply_event("pending", "refund")


def test_unknown_state_rejected():
    with pytest.raises(ValueError):
        apply_event("lost", "pay")


def test_full_flow():
    order = Order()
    assert order.apply("pay") == "paid"
    assert order.apply("ship") == "shipped"
    assert order.history == [("pay", "paid"), ("ship", "shipped")]


def test_cancel_from_pending():
    assert apply_event("pending", "cancel") == "cancelled"


def test_failed_event_leaves_state_untouched():
    order = Order()
    with pytest.raises(ValueError):
        order.apply("ship")
    assert order.state == "pending"
    assert order.history == []


def test_state_unchanged_after_illegal_pay_again():
    order = Order()
    order.apply("pay")
    with pytest.raises(ValueError):
        order.apply("pay")
    assert order.state == "paid"
    assert len(order.history) == 1
