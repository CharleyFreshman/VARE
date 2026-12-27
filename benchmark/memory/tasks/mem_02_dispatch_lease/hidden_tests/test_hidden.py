import pytest

from dispatch import run_once, submit
from jobs import Queue


def test_live_lease_blocks_other_worker():
    q = Queue(lambda: 100.0)
    job = submit(q, "t-a", "req-1")
    assert q.claim(job.job_id, "t-a", 30) is not None
    assert q.claim(job.job_id, "t-a", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    q = Queue(lambda: now[0])
    job = submit(q, "t-a", "req-1")
    q.claim(job.job_id, "t-a", 30)
    now[0] = 130.0
    reclaimed = q.claim(job.job_id, "t-a", 30)
    assert reclaimed is not None and reclaimed.attempts == 2
    assert reclaimed.status == "RUNNING" and reclaimed.lease_until == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    q = Queue(lambda: now[0])
    job = submit(q, "t-a", "req-1")
    q.claim(job.job_id, "t-a", 30)
    now[0] = 130.0
    again = q.claim(job.job_id, "t-a", 10)
    assert again is job and again.attempts == 2 and again.lease_until == 140.0


def test_tenant_mismatch_and_terminal_are_protected():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    assert q.claim(job.job_id, "t-b", 30) is None
    q.finish(job.job_id, ok=True)
    assert q.claim(job.job_id, "t-a", 30) is None
    assert q.get(job.job_id).lease_until is None
    assert q.finish("missing") is None


def test_resubmit_does_not_touch_existing_job_even_when_terminal():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    q.claim(job.job_id, "t-a", 30)
    again = submit(q, "t-a", "req-1")
    assert again is job and again.attempts == 1 and again.status == "RUNNING"
    q.finish(job.job_id, ok=True)
    done = submit(q, "t-a", "req-1")
    assert done is job and done.status == "DONE" and done.attempts == 1


def test_idempotency_is_scoped_by_tenant():
    q = Queue(lambda: 0.0)
    left = submit(q, "t-a", "req-1")
    right = submit(q, "t-b", "req-1")
    assert left is not right and right.status == "QUEUED" and right.attempts == 0
    other = submit(q, "t-a", "req-2")
    assert other is not left and len({left.job_id, right.job_id, other.job_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    with pytest.raises(ValueError):
        q.claim(job.job_id, "t-a", 0)
    with pytest.raises(ValueError):
        q.claim(job.job_id, "t-a", -5)
    with pytest.raises(ValueError):
        q.claim("missing", "t-a", 0)
    with pytest.raises(ValueError):
        q.extend_lease("missing", "t-a", 0)
    assert job.status == "QUEUED" and job.attempts == 0 and job.lease_until is None


def test_extend_lease_renews_only_live_running_lease():
    now = [100.0]
    q = Queue(lambda: now[0])
    job = submit(q, "t-a", "req-1")
    assert q.extend_lease(job.job_id, "t-a", 20) is None
    q.claim(job.job_id, "t-a", 30)
    now[0] = 120.0
    renewed = q.extend_lease(job.job_id, "t-a", 15)
    assert renewed is job and job.lease_until == 135.0 and job.attempts == 1
    assert q.extend_lease(job.job_id, "t-b", 10) is None
    now[0] = 135.0
    assert q.extend_lease(job.job_id, "t-a", 10) is None
    assert job.lease_until == 135.0
    with pytest.raises(ValueError):
        q.extend_lease(job.job_id, "t-a", 0)
    assert q.claim(job.job_id, "t-a", 10) is job and job.attempts == 2


def test_finish_keeps_first_terminal_state():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    q.finish(job.job_id, ok=True)
    again = q.finish(job.job_id, ok=False)
    assert again is job and job.status == "DONE" and job.lease_until is None


def test_requeue_only_failed_jobs_and_preserves_attempts():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    assert q.requeue("t-a", job.job_id) is None
    q.claim(job.job_id, "t-a", 30)
    assert q.requeue("t-a", job.job_id) is None
    q.finish(job.job_id, ok=False)
    assert q.requeue("t-b", job.job_id) is None
    again = q.requeue("t-a", job.job_id)
    assert again is job and job.status == "QUEUED" and job.attempts == 1
    assert job.lease_until is None and submit(q, "t-a", "req-1") is job
    q.claim(job.job_id, "t-a", 30)
    q.finish(job.job_id, ok=True)
    assert q.requeue("t-a", job.job_id) is None
    assert q.requeue("t-a", "missing") is None


def test_running_job_with_missing_lease_is_reclaimable():
    q = Queue(lambda: 100.0)
    job = submit(q, "t-a", "req-1")
    q.claim(job.job_id, "t-a", 30)
    job.lease_until = None
    again = q.claim(job.job_id, "t-a", 5)
    assert again is job and again.attempts == 2 and again.lease_until == 105.0


def test_jobs_lists_only_tenant_in_sorted_order():
    q = Queue(lambda: 0.0)
    second = submit(q, "t-a", "req-2")
    first = submit(q, "t-a", "req-1")
    other = submit(q, "t-b", "req-1")
    assert [j.job_id for j in q.jobs("t-a")] == sorted([first.job_id, second.job_id])
    assert [j.job_id for j in q.jobs("t-b")] == [other.job_id]
    assert q.jobs("t-none") == []


def test_run_once_completes_job():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    assert run_once(q, "t-a", job.job_id).status == "DONE"
    assert run_once(q, "t-a", job.job_id) is None
