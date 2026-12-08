from task_impl import speedups

BASE=dict(W='10',H='10',steps='5',hardware='a',kernel_seconds='10',
          mode='serial',ranks='1',threads='1',decomp='1d',comm='blocking')

def test_simple():
    s=dict(BASE)
    p=dict(s,mode='mpi',kernel_seconds='5',ranks='2')
    assert list(speedups([s,p]).values())==[2]

def test_comm_strategy_is_part_of_group():
    s=dict(BASE)
    p=dict(s,mode='mpi',kernel_seconds='5',ranks='2')
    q=dict(p,comm='overlap',kernel_seconds='2')
    d=speedups([s,p,q])
    assert len(d)==2 and sorted(d.values())==[2,5]
    assert {k[8] for k in d}=={'blocking','overlap'}

def test_missing_baseline_is_dropped():
    s=dict(BASE)
    z=dict(s,hardware='b',mode='mpi',kernel_seconds='1',ranks='2')
    assert speedups([s,z])=={}

def test_median_of_repeats():
    s1=dict(BASE,kernel_seconds='10')
    s2=dict(BASE,kernel_seconds='20')
    p1=dict(BASE,mode='mpi',ranks='2',kernel_seconds='4')
    p2=dict(BASE,mode='mpi',ranks='2',kernel_seconds='5')
    p3=dict(BASE,mode='mpi',ranks='2',kernel_seconds='6')
    assert list(speedups([s1,s2,p1,p2,p3]).values())==[3]
