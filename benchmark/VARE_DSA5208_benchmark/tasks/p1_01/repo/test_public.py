from task_impl import verify_events
def test_normal():
    es=[{'key':'k','kind':'baseline','monotonic_ns':1}]+[{'key':'k','kind':'operation','stage':s,'monotonic_ns':i} for i,s in enumerate(['source_write_v1','client_read_v1','dependent_write_v2'],2)]
    assert verify_events(es)==1
