from ticket_ops import lodge
from ticket_store import TicketBoard


def test_submit_creates_queued_job():
    q = TicketBoard()
    job = lodge(q, "t-a", "req-1")
    assert job.status == "OPEN" and job.tries == 0


def test_repeated_submit_returns_same_job():
    q = TicketBoard()
    first = lodge(q, "t-a", "req-1")
    again = lodge(q, "t-a", "req-1")
    assert again is first
