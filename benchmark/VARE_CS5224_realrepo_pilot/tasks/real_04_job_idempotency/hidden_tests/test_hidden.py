
from jobs import Store,Queue,submit
def test_queued_replay_repairs_uncertain_dispatch():
    s,q=Store(),Queue()
    job,_=submit(s,q,"t","stable","h")
    assert q.sent == [job.job_id]
    same,replay=submit(s,q,"t","stable","h")
    assert replay and same.job_id==job.job_id
    assert q.sent == [job.job_id,job.job_id]
def test_terminal_replay_is_not_dispatched():
    s,q=Store(),Queue(); job,_=submit(s,q,"t","k","h")
    job.status="SUCCEEDED"; submit(s,q,"t","k","h")
    assert q.sent == [job.job_id]
