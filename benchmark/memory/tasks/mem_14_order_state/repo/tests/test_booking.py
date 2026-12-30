from order_flow import place_order
from order_locks import OrderTable


def test_reserve_creates_pending_hold():
    table = OrderTable()
    hold = place_order(table, "alice", "room-1")
    assert hold.status == "NEW" and hold.tries == 0


def test_repeated_reserve_returns_same_hold():
    table = OrderTable()
    first = place_order(table, "alice", "room-1")
    again = place_order(table, "alice", "room-1")
    assert again is first
