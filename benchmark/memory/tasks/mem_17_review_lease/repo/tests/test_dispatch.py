from review_ops import file_review
from review_store import ReviewQueue


def test_submit_creates_queued_job():
    q = ReviewQueue()
    job = file_review(q, "t-a", "req-1")
    assert job.status == "NEW" and job.tries == 0


def test_repeated_submit_returns_same_job():
    q = ReviewQueue()
    first = file_review(q, "t-a", "req-1")
    again = file_review(q, "t-a", "req-1")
    assert again is first
