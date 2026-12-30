from sub_flow import subscribe
from subscriptions import SubscriptionTable


def test_reserve_creates_pending_hold():
    table = SubscriptionTable()
    hold = subscribe(table, "alice", "room-1")
    assert hold.status == "DRAFT" and hold.tries == 0


def test_repeated_reserve_returns_same_hold():
    table = SubscriptionTable()
    first = subscribe(table, "alice", "room-1")
    again = subscribe(table, "alice", "room-1")
    assert again is first
