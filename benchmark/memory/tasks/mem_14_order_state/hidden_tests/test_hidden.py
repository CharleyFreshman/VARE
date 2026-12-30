import pytest

from order_flow import process_once, place_order
from order_locks import OrderTable


def test_live_lease_blocks_second_acquire():
    table = OrderTable(lambda: 100.0)
    hold = place_order(table, "alice", "room-1")
    assert table.take_lock(hold.order_id, "alice", 30) is not None
    assert table.take_lock(hold.order_id, "alice", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    table = OrderTable(lambda: now[0])
    hold = place_order(table, "alice", "room-1")
    table.take_lock(hold.order_id, "alice", 30)
    now[0] = 130.0
    reclaimed = table.take_lock(hold.order_id, "alice", 30)
    assert reclaimed is not None and reclaimed.tries == 2
    assert reclaimed.status == "LOCKED" and reclaimed.deadline == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    table = OrderTable(lambda: now[0])
    hold = place_order(table, "alice", "room-1")
    table.take_lock(hold.order_id, "alice", 30)
    now[0] = 130.0
    again = table.take_lock(hold.order_id, "alice", 10)
    assert again is hold and again.tries == 2 and again.deadline == 140.0


def test_owner_mismatch_and_terminal_are_protected():
    table = OrderTable(lambda: 0.0)
    hold = place_order(table, "alice", "room-1")
    assert table.take_lock(hold.order_id, "bob", 30) is None
    table.complete(hold.order_id, ok=True)
    assert table.take_lock(hold.order_id, "alice", 30) is None
    assert table.get(hold.order_id).deadline is None
    assert table.complete("missing") is None


def test_reserve_does_not_touch_existing_hold_even_when_terminal():
    table = OrderTable(lambda: 0.0)
    hold = place_order(table, "alice", "room-1")
    table.take_lock(hold.order_id, "alice", 30)
    again = place_order(table, "alice", "room-1")
    assert again is hold and again.tries == 1 and again.status == "LOCKED"
    table.complete(hold.order_id, ok=True)
    done = place_order(table, "alice", "room-1")
    assert done is hold and done.status == "FILLED" and done.tries == 1


def test_idempotency_is_scoped_by_owner():
    table = OrderTable(lambda: 0.0)
    left = place_order(table, "alice", "room-1")
    right = place_order(table, "bob", "room-1")
    assert left is not right and right.status == "NEW" and right.tries == 0
    other = place_order(table, "alice", "room-2")
    assert other is not left and len({left.order_id, right.order_id, other.order_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    table = OrderTable(lambda: 0.0)
    hold = place_order(table, "alice", "room-1")
    with pytest.raises(ValueError):
        table.take_lock(hold.order_id, "alice", 0)
    with pytest.raises(ValueError):
        table.take_lock(hold.order_id, "alice", -5)
    assert hold.status == "NEW" and hold.tries == 0 and hold.deadline is None


def test_execute_once_completes_hold():
    table = OrderTable(lambda: 0.0)
    hold = place_order(table, "alice", "room-1")
    assert process_once(table, "alice", hold.order_id).status == "FILLED"
    assert process_once(table, "alice", hold.order_id) is None
