from datetime import datetime,timedelta
from task_impl import purged_split

T=datetime(2026,1,1)

def series(step_minutes,n):
    return [T+timedelta(minutes=step_minutes*i) for i in range(n)]

def test_split():
    t=datetime(2026,1,1); times=[t+timedelta(minutes=5*i) for i in range(20)]
    a,b=purged_split(times,t+timedelta(minutes=60));assert b[0]==12

def test_purge_gap_before_cutoff():
    times=series(5,14)
    train,test=purged_split(times,T+timedelta(minutes=60))
    assert train==list(range(6)) and test==[12,13]

def test_label_window_touching_cutoff_is_purged():
    times=series(30,3)
    train,test=purged_split(times,T+timedelta(minutes=60))
    assert train==[0] and test==[2]

def test_zero_horizon_and_full_range():
    times=series(5,14)
    assert purged_split(times,T+timedelta(minutes=60),0)==(list(range(12)),[12,13])
    assert purged_split(times,T+timedelta(minutes=999))==(list(range(14)),[])
