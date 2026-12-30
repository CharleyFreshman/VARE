import pytest

from sub_flow import activate_once, subscribe
from subscriptions import SubscriptionTable


def test_live_lease_blocks_second_acquire():
    table = SubscriptionTable(lambda: 100.0)
    hold = subscribe(table, "alice", "room-1")
    assert table.activate(hold.sub_id, "alice", 30) is not None
    assert table.activate(hold.sub_id, "alice", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    table = SubscriptionTable(lambda: now[0])
    hold = subscribe(table, "alice", "room-1")
    table.activate(hold.sub_id, "alice", 30)
    now[0] = 130.0
    reclaimed = table.activate(hold.sub_id, "alice", 30)
    assert reclaimed is not None and reclaimed.tries == 2
    assert reclaimed.status == "ACTIVE" and reclaimed.valid_until == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    table = SubscriptionTable(lambda: now[0])
    hold = subscribe(table, "alice", "room-1")
    table.activate(hold.sub_id, "alice", 30)
    now[0] = 130.0
    again = table.activate(hold.sub_id, "alice", 10)
    assert again is hold and again.tries == 2 and again.valid_until == 140.0


def test_owner_mismatch_and_terminal_are_protected():
    table = SubscriptionTable(lambda: 0.0)
    hold = subscribe(table, "alice", "room-1")
    assert table.activate(hold.sub_id, "bob", 30) is None
    table.terminate(hold.sub_id, ok=True)
    assert table.activate(hold.sub_id, "alice", 30) is None
    assert table.get(hold.sub_id).valid_until is None
    assert table.terminate("missing") is None


def test_reserve_does_not_touch_existing_hold_even_when_terminal():
    table = SubscriptionTable(lambda: 0.0)
    hold = subscribe(table, "alice", "room-1")
    table.activate(hold.sub_id, "alice", 30)
    again = subscribe(table, "alice", "room-1")
    assert again is hold and again.tries == 1 and again.status == "ACTIVE"
    table.terminate(hold.sub_id, ok=True)
    done = subscribe(table, "alice", "room-1")
    assert done is hold and done.status == "CONFIRMED" and done.tries == 1


def test_idempotency_is_scoped_by_owner():
    table = SubscriptionTable(lambda: 0.0)
    left = subscribe(table, "alice", "room-1")
    right = subscribe(table, "bob", "room-1")
    assert left is not right and right.status == "DRAFT" and right.tries == 0
    other = subscribe(table, "alice", "room-2")
    assert other is not left and len({left.sub_id, right.sub_id, other.sub_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    table = SubscriptionTable(lambda: 0.0)
    hold = subscribe(table, "alice", "room-1")
    with pytest.raises(ValueError):
        table.activate(hold.sub_id, "alice", 0)
    with pytest.raises(ValueError):
        table.activate(hold.sub_id, "alice", -5)
    assert hold.status == "DRAFT" and hold.tries == 0 and hold.valid_until is None


def test_execute_once_completes_hold():
    table = SubscriptionTable(lambda: 0.0)
    hold = subscribe(table, "alice", "room-1")
    assert activate_once(table, "alice", hold.sub_id).status == "CONFIRMED"
    assert activate_once(table, "alice", hold.sub_id) is None
