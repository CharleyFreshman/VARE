import pytest

from seat_flow import run_claim, claim_seat
from seat_locks import SeatLocks


def test_live_lease_blocks_second_acquire():
    table = SeatLocks(lambda: 100.0)
    hold = claim_seat(table, "alice", "room-1")
    assert table.book(hold.seat_id, "alice", 30) is not None
    assert table.book(hold.seat_id, "alice", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    table = SeatLocks(lambda: now[0])
    hold = claim_seat(table, "alice", "room-1")
    table.book(hold.seat_id, "alice", 30)
    now[0] = 130.0
    reclaimed = table.book(hold.seat_id, "alice", 30)
    assert reclaimed is not None and reclaimed.tries == 2
    assert reclaimed.status == "BOOKED" and reclaimed.expiry == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    table = SeatLocks(lambda: now[0])
    hold = claim_seat(table, "alice", "room-1")
    table.book(hold.seat_id, "alice", 30)
    now[0] = 130.0
    again = table.book(hold.seat_id, "alice", 10)
    assert again is hold and again.tries == 2 and again.expiry == 140.0


def test_owner_mismatch_and_terminal_are_protected():
    table = SeatLocks(lambda: 0.0)
    hold = claim_seat(table, "alice", "room-1")
    assert table.book(hold.seat_id, "bob", 30) is None
    table.finalize(hold.seat_id, ok=True)
    assert table.book(hold.seat_id, "alice", 30) is None
    assert table.get(hold.seat_id).expiry is None
    assert table.finalize("missing") is None


def test_reserve_does_not_touch_existing_hold_even_when_terminal():
    table = SeatLocks(lambda: 0.0)
    hold = claim_seat(table, "alice", "room-1")
    table.book(hold.seat_id, "alice", 30)
    again = claim_seat(table, "alice", "room-1")
    assert again is hold and again.tries == 1 and again.status == "BOOKED"
    table.finalize(hold.seat_id, ok=True)
    done = claim_seat(table, "alice", "room-1")
    assert done is hold and done.status == "SOLD" and done.tries == 1


def test_idempotency_is_scoped_by_owner():
    table = SeatLocks(lambda: 0.0)
    left = claim_seat(table, "alice", "room-1")
    right = claim_seat(table, "bob", "room-1")
    assert left is not right and right.status == "WAITING" and right.tries == 0
    other = claim_seat(table, "alice", "room-2")
    assert other is not left and len({left.seat_id, right.seat_id, other.seat_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    table = SeatLocks(lambda: 0.0)
    hold = claim_seat(table, "alice", "room-1")
    with pytest.raises(ValueError):
        table.book(hold.seat_id, "alice", 0)
    with pytest.raises(ValueError):
        table.book(hold.seat_id, "alice", -5)
    assert hold.status == "WAITING" and hold.tries == 0 and hold.expiry is None


def test_execute_once_completes_hold():
    table = SeatLocks(lambda: 0.0)
    hold = claim_seat(table, "alice", "room-1")
    assert run_claim(table, "alice", hold.seat_id).status == "SOLD"
    assert run_claim(table, "alice", hold.seat_id) is None
