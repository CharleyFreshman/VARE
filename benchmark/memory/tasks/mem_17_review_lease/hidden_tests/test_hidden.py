import pytest

from review_ops import review_once, file_review
from review_store import ReviewQueue


def test_live_lease_blocks_other_worker():
    q = ReviewQueue(lambda: 100.0)
    job = file_review(q, "t-a", "req-1")
    assert q.pick(job.review_id, "t-a", 30) is not None
    assert q.pick(job.review_id, "t-a", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    q = ReviewQueue(lambda: now[0])
    job = file_review(q, "t-a", "req-1")
    q.pick(job.review_id, "t-a", 30)
    now[0] = 130.0
    reclaimed = q.pick(job.review_id, "t-a", 30)
    assert reclaimed is not None and reclaimed.tries == 2
    assert reclaimed.status == "ASSIGNED" and reclaimed.lease_end == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    q = ReviewQueue(lambda: now[0])
    job = file_review(q, "t-a", "req-1")
    q.pick(job.review_id, "t-a", 30)
    now[0] = 130.0
    again = q.pick(job.review_id, "t-a", 10)
    assert again is job and again.tries == 2 and again.lease_end == 140.0


def test_tenant_mismatch_and_terminal_are_protected():
    q = ReviewQueue(lambda: 0.0)
    job = file_review(q, "t-a", "req-1")
    assert q.pick(job.review_id, "t-b", 30) is None
    q.resolve(job.review_id, ok=True)
    assert q.pick(job.review_id, "t-a", 30) is None
    assert q.get(job.review_id).lease_end is None
    assert q.resolve("missing") is None


def test_resubmit_does_not_touch_existing_job_even_when_terminal():
    q = ReviewQueue(lambda: 0.0)
    job = file_review(q, "t-a", "req-1")
    q.pick(job.review_id, "t-a", 30)
    again = file_review(q, "t-a", "req-1")
    assert again is job and again.tries == 1 and again.status == "ASSIGNED"
    q.resolve(job.review_id, ok=True)
    done = file_review(q, "t-a", "req-1")
    assert done is job and done.status == "APPROVED" and done.tries == 1


def test_idempotency_is_scoped_by_tenant():
    q = ReviewQueue(lambda: 0.0)
    left = file_review(q, "t-a", "req-1")
    right = file_review(q, "t-b", "req-1")
    assert left is not right and right.status == "NEW" and right.tries == 0
    other = file_review(q, "t-a", "req-2")
    assert other is not left and len({left.review_id, right.review_id, other.review_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    q = ReviewQueue(lambda: 0.0)
    job = file_review(q, "t-a", "req-1")
    with pytest.raises(ValueError):
        q.pick(job.review_id, "t-a", 0)
    with pytest.raises(ValueError):
        q.pick(job.review_id, "t-a", -5)
    with pytest.raises(ValueError):
        q.pick("missing", "t-a", 0)
    with pytest.raises(ValueError):
        q.refresh("missing", "t-a", 0)
    assert job.status == "NEW" and job.tries == 0 and job.lease_end is None


def test_extend_lease_renews_only_live_running_lease():
    now = [100.0]
    q = ReviewQueue(lambda: now[0])
    job = file_review(q, "t-a", "req-1")
    assert q.refresh(job.review_id, "t-a", 20) is None
    q.pick(job.review_id, "t-a", 30)
    now[0] = 120.0
    renewed = q.refresh(job.review_id, "t-a", 15)
    assert renewed is job and job.lease_end == 135.0 and job.tries == 1
    assert q.refresh(job.review_id, "t-b", 10) is None
    now[0] = 135.0
    assert q.refresh(job.review_id, "t-a", 10) is None
    assert job.lease_end == 135.0
    with pytest.raises(ValueError):
        q.refresh(job.review_id, "t-a", 0)
    assert q.pick(job.review_id, "t-a", 10) is job and job.tries == 2


def test_finish_keeps_first_terminal_state():
    q = ReviewQueue(lambda: 0.0)
    job = file_review(q, "t-a", "req-1")
    q.resolve(job.review_id, ok=True)
    again = q.resolve(job.review_id, ok=False)
    assert again is job and job.status == "APPROVED" and job.lease_end is None


def test_requeue_only_failed_jobs_and_preserves_attempts():
    q = ReviewQueue(lambda: 0.0)
    job = file_review(q, "t-a", "req-1")
    assert q.reopen("t-a", job.review_id) is None
    q.pick(job.review_id, "t-a", 30)
    assert q.reopen("t-a", job.review_id) is None
    q.resolve(job.review_id, ok=False)
    assert q.reopen("t-b", job.review_id) is None
    again = q.reopen("t-a", job.review_id)
    assert again is job and job.status == "NEW" and job.tries == 1
    assert job.lease_end is None and file_review(q, "t-a", "req-1") is job
    q.pick(job.review_id, "t-a", 30)
    q.resolve(job.review_id, ok=True)
    assert q.reopen("t-a", job.review_id) is None
    assert q.reopen("t-a", "missing") is None


def test_running_job_with_missing_lease_is_reclaimable():
    q = ReviewQueue(lambda: 100.0)
    job = file_review(q, "t-a", "req-1")
    q.pick(job.review_id, "t-a", 30)
    job.lease_end = None
    again = q.pick(job.review_id, "t-a", 5)
    assert again is job and again.tries == 2 and again.lease_end == 105.0


def test_jobs_lists_only_tenant_in_sorted_order():
    q = ReviewQueue(lambda: 0.0)
    second = file_review(q, "t-a", "req-2")
    first = file_review(q, "t-a", "req-1")
    other = file_review(q, "t-b", "req-1")
    assert [j.review_id for j in q.by_team("t-a")] == sorted([first.review_id, second.review_id])
    assert [j.review_id for j in q.by_team("t-b")] == [other.review_id]
    assert q.by_team("t-none") == []


def test_run_once_completes_job():
    q = ReviewQueue(lambda: 0.0)
    job = file_review(q, "t-a", "req-1")
    assert review_once(q, "t-a", job.review_id).status == "APPROVED"
    assert review_once(q, "t-a", job.review_id) is None
