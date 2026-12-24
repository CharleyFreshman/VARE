from dispatch import submit
from jobs import Queue


def test_submit_creates_queued_job():
    q = Queue()
    job = submit(q, "t-a", "req-1")
    assert job.status == "QUEUED" and job.attempts == 0


def test_repeated_submit_returns_same_job():
    q = Queue()
    first = submit(q, "t-a", "req-1")
    again = submit(q, "t-a", "req-1")
    assert again is first
