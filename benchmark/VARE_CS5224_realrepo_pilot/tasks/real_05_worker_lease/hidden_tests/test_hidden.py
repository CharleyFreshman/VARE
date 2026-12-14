
from datetime import datetime,timezone,timedelta
from jobs import Store,Job,RUNNING,SUCCEEDED
def test_expired_lease_can_be_reclaimed():
    clock=[datetime(2026,1,1,tzinfo=timezone.utc)]
    s=Store(lambda:clock[0]); s.put(Job("j","t"))
    first=s.claim("j","t",30)
    clock[0]+=timedelta(seconds=31)
    second=s.claim("j","t",30)
    assert second is not None and second.attempts==2 and second.status==RUNNING
def test_terminal_job_cannot_be_reclaimed():
    s=Store(); s.put(Job("j","t",status=SUCCEEDED))
    assert s.claim("j","t",30) is None
