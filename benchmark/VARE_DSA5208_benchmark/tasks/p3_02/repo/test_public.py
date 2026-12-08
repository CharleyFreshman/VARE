from task_impl import split,blocks
def test_even():
    assert split(8,2,1)==(4,4)
    assert blocks(4,4,2,2)==[(0,0,2,2),(0,2,2,2),(2,0,2,2),(2,2,2,2)]
