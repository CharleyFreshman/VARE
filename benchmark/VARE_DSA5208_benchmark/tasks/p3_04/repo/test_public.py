from task_impl import speedups
def test_simple():
    s=dict(W='10',H='10',steps='5',hardware='a',kernel_seconds='10',mode='serial',ranks='1',threads='1',decomp='1d',comm='blocking')
    p=dict(s,mode='mpi',kernel_seconds='5',ranks='2')
    assert list(speedups([s,p]).values())==[2]
