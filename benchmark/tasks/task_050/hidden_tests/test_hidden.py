from task_impl import speedups

BASE=dict(W='10',H='10',steps='5',hardware='a',kernel_seconds='10',
          mode='serial',ranks='1',threads='1',decomp='1d',comm='blocking')

def mpi(**kw):
    row=dict(BASE,mode='mpi',kernel_seconds='5',ranks='2')
    row.update(kw)
    return row

def test_comm_separated():
    d=speedups([dict(BASE),mpi(),mpi(comm='overlap',kernel_seconds='2')])
    assert sorted(d.values())==[2.0,5.0]
    assert len(d)==2

def test_mode_separated():
    d=speedups([dict(BASE),mpi(),mpi(mode='omp',threads='4')])
    assert len(d)==2
    assert {k[4] for k in d}=={'mpi','omp'}

def test_ranks_threads_decomp_separated():
    rows=[dict(BASE),mpi(),mpi(ranks='4'),mpi(threads='2'),mpi(decomp='2d')]
    d=speedups(rows)
    assert len(d)==4
    assert {k[5] for k in d}=={'2','4'}

def test_key_layout():
    d=speedups([dict(BASE),mpi()])
    (k,),=(list(d),)
    assert k==('10','10','5','a','mpi','2','1','1d','blocking')

def test_even_median_baseline():
    rows=[dict(BASE,kernel_seconds='10'),dict(BASE,kernel_seconds='20'),
          mpi(kernel_seconds='5'),mpi(kernel_seconds='15')]
    assert list(speedups(rows).values())==[1.5]

def test_nonpositive_parallel_time_dropped():
    assert speedups([dict(BASE),mpi(kernel_seconds='0')])=={}

def test_unmatched_hardware_and_steps():
    rows=[dict(BASE),mpi(hardware='b'),mpi(steps='6'),mpi(comm='overlap',kernel_seconds='4')]
    d=speedups(rows)
    assert len(d)==1 and list(d.values())==[2.5]
