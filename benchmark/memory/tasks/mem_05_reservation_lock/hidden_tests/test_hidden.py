import pytest

from booking import execute_once, reserve
from locks import ReservationTable


def test_live_lease_blocks_second_acquire():
    table = ReservationTable(lambda: 100.0)
    hold = reserve(table, "alice", "room-1")
    assert table.acquire(hold.hold_id, "alice", 30) is not None
    assert table.acquire(hold.hold_id, "alice", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    table = ReservationTable(lambda: now[0])
    hold = reserve(table, "alice", "room-1")
    table.acquire(hold.hold_id, "alice", 30)
    now[0] = 130.0
    reclaimed = table.acquire(hold.hold_id, "alice", 30)
    assert reclaimed is not None and reclaimed.attempts == 2
    assert reclaimed.status == "HELD" and reclaimed.expires_at == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    table = ReservationTable(lambda: now[0])
    hold = reserve(table, "alice", "room-1")
    table.acquire(hold.hold_id, "alice", 30)
    now[0] = 130.0
    again = table.acquire(hold.hold_id, "alice", 10)
    assert again is hold and again.attempts == 2 and again.expires_at == 140.0


def test_owner_mismatch_and_terminal_are_protected():
    table = ReservationTable(lambda: 0.0)
    hold = reserve(table, "alice", "room-1")
    assert table.acquire(hold.hold_id, "bob", 30) is None
    table.settle(hold.hold_id, ok=True)
    assert table.acquire(hold.hold_id, "alice", 30) is None
    assert table.get(hold.hold_id).expires_at is None
    assert table.settle("missing") is None


def test_reserve_does_not_touch_existing_hold_even_when_terminal():
    table = ReservationTable(lambda: 0.0)
    hold = reserve(table, "alice", "room-1")
    table.acquire(hold.hold_id, "alice", 30)
    again = reserve(table, "alice", "room-1")
    assert again is hold and again.attempts == 1 and again.status == "HELD"
    table.settle(hold.hold_id, ok=True)
    done = reserve(table, "alice", "room-1")
    assert done is hold and done.status == "COMMITTED" and done.attempts == 1


def test_idempotency_is_scoped_by_owner():
    table = ReservationTable(lambda: 0.0)
    left = reserve(table, "alice", "room-1")
    right = reserve(table, "bob", "room-1")
    assert left is not right and right.status == "PENDING" and right.attempts == 0
    other = reserve(table, "alice", "room-2")
    assert other is not left and len({left.hold_id, right.hold_id, other.hold_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    table = ReservationTable(lambda: 0.0)
    hold = reserve(table, "alice", "room-1")
    with pytest.raises(ValueError):
        table.acquire(hold.hold_id, "alice", 0)
    with pytest.raises(ValueError):
        table.acquire(hold.hold_id, "alice", -5)
    assert hold.status == "PENDING" and hold.attempts == 0 and hold.expires_at is None


def test_execute_once_completes_hold():
    table = ReservationTable(lambda: 0.0)
    hold = reserve(table, "alice", "room-1")
    assert execute_once(table, "alice", hold.hold_id).status == "COMMITTED"
    assert execute_once(table, "alice", hold.hold_id) is None
