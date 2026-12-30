import pytest

from worker_ops import do_once, enqueue
from worker_store import WorkerPool


def test_live_lease_blocks_other_worker():
    q = WorkerPool(lambda: 100.0)
    job = enqueue(q, "t-a", "req-1")
    assert q.grab(job.work_id, "t-a", 30) is not None
    assert q.grab(job.work_id, "t-a", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    q = WorkerPool(lambda: now[0])
    job = enqueue(q, "t-a", "req-1")
    q.grab(job.work_id, "t-a", 30)
    now[0] = 130.0
    reclaimed = q.grab(job.work_id, "t-a", 30)
    assert reclaimed is not None and reclaimed.retries == 2
    assert reclaimed.status == "ACTIVE" and reclaimed.lease_end == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    q = WorkerPool(lambda: now[0])
    job = enqueue(q, "t-a", "req-1")
    q.grab(job.work_id, "t-a", 30)
    now[0] = 130.0
    again = q.grab(job.work_id, "t-a", 10)
    assert again is job and again.retries == 2 and again.lease_end == 140.0


def test_tenant_mismatch_and_terminal_are_protected():
    q = WorkerPool(lambda: 0.0)
    job = enqueue(q, "t-a", "req-1")
    assert q.grab(job.work_id, "t-b", 30) is None
    q.mark_done(job.work_id, ok=True)
    assert q.grab(job.work_id, "t-a", 30) is None
    assert q.get(job.work_id).lease_end is None
    assert q.mark_done("missing") is None


def test_resubmit_does_not_touch_existing_job_even_when_terminal():
    q = WorkerPool(lambda: 0.0)
    job = enqueue(q, "t-a", "req-1")
    q.grab(job.work_id, "t-a", 30)
    again = enqueue(q, "t-a", "req-1")
    assert again is job and again.retries == 1 and again.status == "ACTIVE"
    q.mark_done(job.work_id, ok=True)
    done = enqueue(q, "t-a", "req-1")
    assert done is job and done.status == "COMPLETE" and done.retries == 1


def test_idempotency_is_scoped_by_tenant():
    q = WorkerPool(lambda: 0.0)
    left = enqueue(q, "t-a", "req-1")
    right = enqueue(q, "t-b", "req-1")
    assert left is not right and right.status == "PENDING" and right.retries == 0
    other = enqueue(q, "t-a", "req-2")
    assert other is not left and len({left.work_id, right.work_id, other.work_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    q = WorkerPool(lambda: 0.0)
    job = enqueue(q, "t-a", "req-1")
    with pytest.raises(ValueError):
        q.grab(job.work_id, "t-a", 0)
    with pytest.raises(ValueError):
        q.grab(job.work_id, "t-a", -5)
    with pytest.raises(ValueError):
        q.grab("missing", "t-a", 0)
    with pytest.raises(ValueError):
        q.push_expiry("missing", "t-a", 0)
    assert job.status == "PENDING" and job.retries == 0 and job.lease_end is None


def test_extend_lease_renews_only_live_running_lease():
    now = [100.0]
    q = WorkerPool(lambda: now[0])
    job = enqueue(q, "t-a", "req-1")
    assert q.push_expiry(job.work_id, "t-a", 20) is None
    q.grab(job.work_id, "t-a", 30)
    now[0] = 120.0
    renewed = q.push_expiry(job.work_id, "t-a", 15)
    assert renewed is job and job.lease_end == 135.0 and job.retries == 1
    assert q.push_expiry(job.work_id, "t-b", 10) is None
    now[0] = 135.0
    assert q.push_expiry(job.work_id, "t-a", 10) is None
    assert job.lease_end == 135.0
    with pytest.raises(ValueError):
        q.push_expiry(job.work_id, "t-a", 0)
    assert q.grab(job.work_id, "t-a", 10) is job and job.retries == 2


def test_finish_keeps_first_terminal_state():
    q = WorkerPool(lambda: 0.0)
    job = enqueue(q, "t-a", "req-1")
    q.mark_done(job.work_id, ok=True)
    again = q.mark_done(job.work_id, ok=False)
    assert again is job and job.status == "COMPLETE" and job.lease_end is None


def test_requeue_only_failed_jobs_and_preserves_attempts():
    q = WorkerPool(lambda: 0.0)
    job = enqueue(q, "t-a", "req-1")
    assert q.retry_job("t-a", job.work_id) is None
    q.grab(job.work_id, "t-a", 30)
    assert q.retry_job("t-a", job.work_id) is None
    q.mark_done(job.work_id, ok=False)
    assert q.retry_job("t-b", job.work_id) is None
    again = q.retry_job("t-a", job.work_id)
    assert again is job and job.status == "PENDING" and job.retries == 1
    assert job.lease_end is None and enqueue(q, "t-a", "req-1") is job
    q.grab(job.work_id, "t-a", 30)
    q.mark_done(job.work_id, ok=True)
    assert q.retry_job("t-a", job.work_id) is None
    assert q.retry_job("t-a", "missing") is None


def test_running_job_with_missing_lease_is_reclaimable():
    q = WorkerPool(lambda: 100.0)
    job = enqueue(q, "t-a", "req-1")
    q.grab(job.work_id, "t-a", 30)
    job.lease_end = None
    again = q.grab(job.work_id, "t-a", 5)
    assert again is job and again.retries == 2 and again.lease_end == 105.0


def test_jobs_lists_only_tenant_in_sorted_order():
    q = WorkerPool(lambda: 0.0)
    second = enqueue(q, "t-a", "req-2")
    first = enqueue(q, "t-a", "req-1")
    other = enqueue(q, "t-b", "req-1")
    assert [j.work_id for j in q.list_items("t-a")] == sorted([first.work_id, second.work_id])
    assert [j.work_id for j in q.list_items("t-b")] == [other.work_id]
    assert q.list_items("t-none") == []


def test_run_once_completes_job():
    q = WorkerPool(lambda: 0.0)
    job = enqueue(q, "t-a", "req-1")
    assert do_once(q, "t-a", job.work_id).status == "COMPLETE"
    assert do_once(q, "t-a", job.work_id) is None
