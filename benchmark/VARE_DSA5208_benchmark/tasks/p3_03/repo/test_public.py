from task_impl import neighbours
def test_2x2():
    n=neighbours(2,2,0);assert n['N']==2 and n['S']==2 and n['W']==1
