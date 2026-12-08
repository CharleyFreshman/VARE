from datetime import datetime,timedelta
from task_impl import purged_split
def test_purge():
    t=datetime(2026,1,1);times=[t+timedelta(minutes=5*i) for i in range(14)]
    a,b=purged_split(times,t+timedelta(minutes=60))
    assert a==list(range(6)) and b==[12,13]
