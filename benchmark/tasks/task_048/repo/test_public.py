import pytest
from task_impl import split,blocks

def test_even():
    assert split(8,2,1)==(4,4)
    assert blocks(4,4,2,2)==[(0,0,2,2),(0,2,2,2),(2,0,2,2),(2,2,2,2)]

def test_uneven_split_offsets():
    assert [split(5,3,i) for i in range(3)]==[(2,0),(2,2),(1,4)]

def test_blocks_cover_all_cells():
    b=blocks(5,13,2,4)
    assert sum(h*w for _,_,h,w in b)==65
    assert b[4]==(3,0,2,4)
    assert b==[(0,0,3,4),(0,4,3,3),(0,7,3,3),(0,10,3,3),
               (3,0,2,4),(3,4,2,3),(3,7,2,3),(3,10,2,3)]

def test_invalid_args():
    for args in ((8,0,0),(8,2,-1),(8,2,2),(8,-1,0)):
        with pytest.raises(ValueError):
            split(*args)
