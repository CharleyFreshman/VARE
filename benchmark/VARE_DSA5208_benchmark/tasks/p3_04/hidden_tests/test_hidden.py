from task_impl import speedups
def test_hardware_and_comm():
    s=dict(W='10',H='10',steps='5',hardware='a',kernel_seconds='10',mode='serial',ranks='1',threads='1',decomp='1d',comm='blocking')
    p=dict(s,mode='mpi',kernel_seconds='5',ranks='2')
    q=dict(p,comm='overlap',kernel_seconds='2')
    z=dict(p,hardware='b',kernel_seconds='1')
    d=speedups([s,p,q,z]);assert len(d)==2 and sorted(d.values())==[2,5]
