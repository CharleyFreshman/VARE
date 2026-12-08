from task_impl import split,blocks
def test_uneven():
    assert [split(5,3,i) for i in range(3)]==[(2,0),(2,2),(1,4)]
    b=blocks(5,13,2,4)
    assert sum(h*w for _,_,h,w in b)==65
    assert b[4]==(3,0,2,4)
