from seat_flow import claim_seat
from seat_locks import SeatLocks


def test_reserve_creates_pending_hold():
    table = SeatLocks()
    hold = claim_seat(table, "alice", "room-1")
    assert hold.status == "WAITING" and hold.tries == 0


def test_repeated_reserve_returns_same_hold():
    table = SeatLocks()
    first = claim_seat(table, "alice", "room-1")
    again = claim_seat(table, "alice", "room-1")
    assert again is first
