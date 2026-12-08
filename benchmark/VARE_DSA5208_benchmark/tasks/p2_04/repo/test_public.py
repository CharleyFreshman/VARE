from datetime import datetime,timedelta
from task_impl import purged_split
def test_split():
    t=datetime(2026,1,1); times=[t+timedelta(minutes=5*i) for i in range(20)]
    a,b=purged_split(times,t+timedelta(minutes=60));assert b[0]==12
