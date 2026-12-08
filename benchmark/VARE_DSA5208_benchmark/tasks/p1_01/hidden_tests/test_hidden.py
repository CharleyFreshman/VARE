import pytest
from task_impl import verify_events
def test_interleaved_and_bad():
    es=[]
    for k in ('a','b'):
        es.extend([{'key':k,'kind':'baseline','monotonic_ns':1}]+[{'key':k,'kind':'operation','stage':s,'monotonic_ns':i} for i,s in enumerate(['source_write_v1','client_read_v1','dependent_write_v2'],2)])
    assert verify_events(es)==2
    for bad in (es[:-1],es+[es[0]],es[:2]+[dict(es[2],monotonic_ns=2)]+es[3:]):
        with pytest.raises(ValueError): verify_events(bad)
