from task_impl import neighbours
def test_same_rank_multiple_directions():
    n=neighbours(1,2,0)
    assert len(n)==8 and n['N']==0 and n['S']==0 and n['W']==1 and n['E']==1
    assert neighbours(1,1,0)==dict.fromkeys(('N','S','W','E','NW','NE','SW','SE'),0)
