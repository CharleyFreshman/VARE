from worker_ops import enqueue
from worker_store import WorkerPool


def test_submit_creates_queued_job():
    q = WorkerPool()
    job = enqueue(q, "t-a", "req-1")
    assert job.status == "PENDING" and job.retries == 0


def test_repeated_submit_returns_same_job():
    q = WorkerPool()
    first = enqueue(q, "t-a", "req-1")
    again = enqueue(q, "t-a", "req-1")
    assert again is first
