from booking import reserve
from locks import ReservationTable


def test_reserve_creates_pending_hold():
    table = ReservationTable()
    hold = reserve(table, "alice", "room-1")
    assert hold.status == "PENDING" and hold.attempts == 0


def test_repeated_reserve_returns_same_hold():
    table = ReservationTable()
    first = reserve(table, "alice", "room-1")
    again = reserve(table, "alice", "room-1")
    assert again is first
