import pytest
from task_impl import verify_events

STAGES=['source_write_v1','client_read_v1','dependent_write_v2']

def build(key,times,base=1):
    es=[{'key':key,'kind':'baseline','monotonic_ns':base}]
    es+=[{'key':key,'kind':'operation','stage':s,'monotonic_ns':t} for s,t in zip(STAGES,times)]
    return es

def test_interleaved_keys_and_empty_input():
    es=build('a',[2,3,4])+build('b',[10,11,12])
    assert verify_events(es)==2
    assert verify_events([])==0
    assert verify_events([{'key':'k','kind':'probe','stage':'x','monotonic_ns':0}])==0

def test_equal_timestamps_are_rejected():
    with pytest.raises(ValueError): verify_events(build('k',[1,2,3]))
    with pytest.raises(ValueError): verify_events(build('k',[2,2,3]))
    with pytest.raises(ValueError): verify_events(build('k',[2,3,3]))

def test_missing_duplicate_and_out_of_order():
    es=build('k',[2,3,4])
    with pytest.raises(ValueError): verify_events(es[:-1])
    with pytest.raises(ValueError): verify_events(es+[dict(es[1])])
    with pytest.raises(ValueError): verify_events(build('k',[4,3,2]))
