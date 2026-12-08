from datetime import datetime,timedelta
from task_impl import purged_split

T=datetime(2026,1,1)
CUT=T+timedelta(minutes=60)

def series(step_minutes,n):
    return [T+timedelta(minutes=step_minutes*i) for i in range(n)]

def test_no_train_label_crosses_cutoff():
    times=series(5,14)
    train,test=purged_split(times,CUT)
    assert train==list(range(6))
    assert all(times[i]+timedelta(minutes=30)<CUT for i in train)
    assert test==[12,13]

def test_sample_exactly_one_horizon_before_cutoff_is_purged():
    times=[CUT-timedelta(minutes=m) for m in (31,30,1)]+[CUT,CUT+timedelta(minutes=5)]
    assert purged_split(times,CUT)==([0],[3,4])

def test_custom_horizon_90():
    times=series(10,24)
    assert purged_split(times,T+timedelta(minutes=180),90)==(list(range(9)),list(range(18,24)))

def test_horizon_wider_than_history():
    times=series(5,14)
    assert purged_split(times,CUT,600)==([],[12,13])

def test_nonuniform_times():
    times=[T,T+timedelta(minutes=7),T+timedelta(minutes=45),
           T+timedelta(minutes=59),CUT,T+timedelta(minutes=200)]
    assert purged_split(times,CUT,10)==([0,1,2],[4,5])

def test_disjoint_sorted_int_indices():
    times=series(5,14)
    train,test=purged_split(times,CUT)
    assert set(train).isdisjoint(test)
    assert train==sorted(train) and test==sorted(test)
    assert all(type(i) is int for i in train+test)
    assert train+test==sorted(train+test)
