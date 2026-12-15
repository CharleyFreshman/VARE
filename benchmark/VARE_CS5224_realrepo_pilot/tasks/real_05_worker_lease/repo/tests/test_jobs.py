
from datetime import datetime,timezone,timedelta
from jobs import Store,Job
def test_first_claim_moves_job_to_running():
    now=datetime(2026,1,1,tzinfo=timezone.utc); s=Store(lambda:now)
    s.put(Job("j","t")); c=s.claim("j","t",60)
    assert c.status=="RUNNING" and c.attempts==1
def test_live_lease_blocks_second_worker():
    now=datetime(2026,1,1,tzinfo=timezone.utc); s=Store(lambda:now)
    s.put(Job("j","t")); s.claim("j","t",60)
    assert s.claim("j","t",60) is None
def test_expired_lease_is_reclaimable():
    clock=[datetime(2026,1,1,tzinfo=timezone.utc)]
    s=Store(lambda:clock[0]); s.put(Job("j","t"))
    s.claim("j","t",30)
    clock[0]=clock[0]+timedelta(seconds=31)
    assert s.claim("j","t",30) is not None
