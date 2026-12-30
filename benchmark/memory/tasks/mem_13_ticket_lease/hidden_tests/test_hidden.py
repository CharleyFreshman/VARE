import pytest

from ticket_ops import handle_once, lodge
from ticket_store import TicketBoard


def test_live_lease_blocks_other_worker():
    q = TicketBoard(lambda: 100.0)
    job = lodge(q, "t-a", "req-1")
    assert q.take(job.ticket_id, "t-a", 30) is not None
    assert q.take(job.ticket_id, "t-a", 30) is None


def test_expired_lease_is_reclaimable_and_counts_attempt():
    now = [100.0]
    q = TicketBoard(lambda: now[0])
    job = lodge(q, "t-a", "req-1")
    q.take(job.ticket_id, "t-a", 30)
    now[0] = 130.0
    reclaimed = q.take(job.ticket_id, "t-a", 30)
    assert reclaimed is not None and reclaimed.tries == 2
    assert reclaimed.status == "WORKING" and reclaimed.expires_at == 160.0


def test_lease_expiry_boundary_equal_now_is_reclaimable():
    now = [100.0]
    q = TicketBoard(lambda: now[0])
    job = lodge(q, "t-a", "req-1")
    q.take(job.ticket_id, "t-a", 30)
    now[0] = 130.0
    again = q.take(job.ticket_id, "t-a", 10)
    assert again is job and again.tries == 2 and again.expires_at == 140.0


def test_tenant_mismatch_and_terminal_are_protected():
    q = TicketBoard(lambda: 0.0)
    job = lodge(q, "t-a", "req-1")
    assert q.take(job.ticket_id, "t-b", 30) is None
    q.close(job.ticket_id, ok=True)
    assert q.take(job.ticket_id, "t-a", 30) is None
    assert q.get(job.ticket_id).expires_at is None
    assert q.close("missing") is None


def test_resubmit_does_not_touch_existing_job_even_when_terminal():
    q = TicketBoard(lambda: 0.0)
    job = lodge(q, "t-a", "req-1")
    q.take(job.ticket_id, "t-a", 30)
    again = lodge(q, "t-a", "req-1")
    assert again is job and again.tries == 1 and again.status == "WORKING"
    q.close(job.ticket_id, ok=True)
    done = lodge(q, "t-a", "req-1")
    assert done is job and done.status == "CLOSED" and done.tries == 1


def test_idempotency_is_scoped_by_tenant():
    q = TicketBoard(lambda: 0.0)
    left = lodge(q, "t-a", "req-1")
    right = lodge(q, "t-b", "req-1")
    assert left is not right and right.status == "OPEN" and right.tries == 0
    other = lodge(q, "t-a", "req-2")
    assert other is not left and len({left.ticket_id, right.ticket_id, other.ticket_id}) == 3


def test_non_positive_lease_is_rejected_without_mutation():
    q = TicketBoard(lambda: 0.0)
    job = lodge(q, "t-a", "req-1")
    with pytest.raises(ValueError):
        q.take(job.ticket_id, "t-a", 0)
    with pytest.raises(ValueError):
        q.take(job.ticket_id, "t-a", -5)
    with pytest.raises(ValueError):
        q.take("missing", "t-a", 0)
    with pytest.raises(ValueError):
        q.renew("missing", "t-a", 0)
    assert job.status == "OPEN" and job.tries == 0 and job.expires_at is None


def test_extend_lease_renews_only_live_running_lease():
    now = [100.0]
    q = TicketBoard(lambda: now[0])
    job = lodge(q, "t-a", "req-1")
    assert q.renew(job.ticket_id, "t-a", 20) is None
    q.take(job.ticket_id, "t-a", 30)
    now[0] = 120.0
    renewed = q.renew(job.ticket_id, "t-a", 15)
    assert renewed is job and job.expires_at == 135.0 and job.tries == 1
    assert q.renew(job.ticket_id, "t-b", 10) is None
    now[0] = 135.0
    assert q.renew(job.ticket_id, "t-a", 10) is None
    assert job.expires_at == 135.0
    with pytest.raises(ValueError):
        q.renew(job.ticket_id, "t-a", 0)
    assert q.take(job.ticket_id, "t-a", 10) is job and job.tries == 2


def test_finish_keeps_first_terminal_state():
    q = TicketBoard(lambda: 0.0)
    job = lodge(q, "t-a", "req-1")
    q.close(job.ticket_id, ok=True)
    again = q.close(job.ticket_id, ok=False)
    assert again is job and job.status == "CLOSED" and job.expires_at is None


def test_requeue_only_failed_jobs_and_preserves_attempts():
    q = TicketBoard(lambda: 0.0)
    job = lodge(q, "t-a", "req-1")
    assert q.reopen("t-a", job.ticket_id) is None
    q.take(job.ticket_id, "t-a", 30)
    assert q.reopen("t-a", job.ticket_id) is None
    q.close(job.ticket_id, ok=False)
    assert q.reopen("t-b", job.ticket_id) is None
    again = q.reopen("t-a", job.ticket_id)
    assert again is job and job.status == "OPEN" and job.tries == 1
    assert job.expires_at is None and lodge(q, "t-a", "req-1") is job
    q.take(job.ticket_id, "t-a", 30)
    q.close(job.ticket_id, ok=True)
    assert q.reopen("t-a", job.ticket_id) is None
    assert q.reopen("t-a", "missing") is None


def test_running_job_with_missing_lease_is_reclaimable():
    q = TicketBoard(lambda: 100.0)
    job = lodge(q, "t-a", "req-1")
    q.take(job.ticket_id, "t-a", 30)
    job.expires_at = None
    again = q.take(job.ticket_id, "t-a", 5)
    assert again is job and again.tries == 2 and again.expires_at == 105.0


def test_jobs_lists_only_tenant_in_sorted_order():
    q = TicketBoard(lambda: 0.0)
    second = lodge(q, "t-a", "req-2")
    first = lodge(q, "t-a", "req-1")
    other = lodge(q, "t-b", "req-1")
    assert [j.ticket_id for j in q.list_tickets("t-a")] == sorted([first.ticket_id, second.ticket_id])
    assert [j.ticket_id for j in q.list_tickets("t-b")] == [other.ticket_id]
    assert q.list_tickets("t-none") == []


def test_run_once_completes_job():
    q = TicketBoard(lambda: 0.0)
    job = lodge(q, "t-a", "req-1")
    assert handle_once(q, "t-a", job.ticket_id).status == "CLOSED"
    assert handle_once(q, "t-a", job.ticket_id) is None
