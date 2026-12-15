
import pytest
from jobs import Store,Queue,submit,IdempotencyConflict
def test_same_key_same_body_reuses_job():
    s,q=Store(),Queue()
    a,_=submit(s,q,"t","k","h"); b,replay=submit(s,q,"t","k","h")
    assert a.job_id==b.job_id and replay
def test_changed_body_conflicts():
    s,q=Store(),Queue(); submit(s,q,"t","k","h")
    with pytest.raises(IdempotencyConflict): submit(s,q,"t","k","other")
def test_queued_replay_redispatches():
    s,q=Store(),Queue(); job,_=submit(s,q,"t","replay","h")
    submit(s,q,"t","replay","h")
    assert q.sent==[job.job_id,job.job_id]
