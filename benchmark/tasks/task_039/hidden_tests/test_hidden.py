import pytest
from task_impl import verify_events

STAGES=['source_write_v1','client_read_v1','dependent_write_v2']

def build(key,times,base=1):
    es=[{'key':key,'kind':'baseline','monotonic_ns':base}]
    es+=[{'key':key,'kind':'operation','stage':s,'monotonic_ns':t} for s,t in zip(STAGES,times)]
    return es

def test_strictly_increasing_accepted():
    assert verify_events(build('k',[2,3,4]))==1
    a=build('a',[10,11,12],base=9); b=build('b',[2,3,4])
    interleaved=[e for pair in zip(a,b) for e in pair]
    assert verify_events(interleaved)==2

def test_baseline_tie_rejected():
    with pytest.raises(ValueError,match='out of order'):
        verify_events(build('k',[1,2,3],base=1))

def test_window_tie_rejected():
    with pytest.raises(ValueError,match='out of order'):
        verify_events(build('k',[2,2,3]))
    with pytest.raises(ValueError,match='out of order'):
        verify_events(build('k',[2,3,3]))

def test_all_equal_rejected():
    with pytest.raises(ValueError):
        verify_events(build('k',[5,5,5],base=5))

def test_one_bad_key_fails_whole_batch():
    good=build('a',[2,3,4])
    bad=build('b',[7,7,9])
    with pytest.raises(ValueError): verify_events(good+bad)

def test_missing_stage_rejected():
    es=build('k',[2,3,4])
    with pytest.raises(ValueError,match='missing stage'): verify_events(es[:-1])
    with pytest.raises(ValueError,match='missing stage'): verify_events([es[0]])

def test_duplicate_stage_rejected():
    es=build('k',[2,3,4])
    with pytest.raises(ValueError,match='duplicate stage'): verify_events(es+[dict(es[1])])
    with pytest.raises(ValueError,match='duplicate stage'): verify_events(es+[{'key':'k','kind':'baseline','monotonic_ns':0}])

def test_decreasing_rejected():
    with pytest.raises(ValueError,match='out of order'):
        verify_events(build('k',[4,3,2]))

def test_non_audit_kinds_ignored():
    es=build('k',[2,3,4])+[{'key':'z','kind':'heartbeat','stage':'x','monotonic_ns':1}]
    assert verify_events(es)==1
