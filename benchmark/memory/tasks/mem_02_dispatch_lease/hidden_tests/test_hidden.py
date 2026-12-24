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
    assert reclaimed.lease_until == 160.0


def test_tenant_mismatch_and_terminal_are_protected():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    assert q.claim(job.job_id, "t-b", 30) is None
    q.finish(job.job_id, ok=True)
    assert q.claim(job.job_id, "t-a", 30) is None
    assert q.get(job.job_id).lease_until is None


def test_resubmit_does_not_reset_running_job():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    q.claim(job.job_id, "t-a", 30)
    again = submit(q, "t-a", "req-1")
    assert again is job and again.attempts == 1 and again.status == "RUNNING"


def test_run_once_completes_job():
    q = Queue(lambda: 0.0)
    job = submit(q, "t-a", "req-1")
    assert run_once(q, "t-a", job.job_id).status == "DONE"
    assert run_once(q, "t-a", job.job_id) is None
