import pytest
from task_impl import split,blocks

def test_split_fewer_cells_than_parts():
    assert [split(2,5,i) for i in range(5)]==[(1,0),(1,1),(0,2),(0,2),(0,2)]

def test_split_zero_total():
    assert [split(0,3,i) for i in range(3)]==[(0,0),(0,0),(0,0)]

def test_split_exact_multiple():
    assert [split(7,7,i) for i in range(7)]==[(1,i) for i in range(7)]

def test_blocks_3x7_offsets():
    assert blocks(3,7,3,3)==[(0,0,1,3),(0,3,1,2),(0,5,1,2),
                             (1,0,1,3),(1,3,1,2),(1,5,1,2),
                             (2,0,1,3),(2,3,1,2),(2,5,1,2)]

def test_blocks_single_block():
    assert blocks(1,1,1,1)==[(0,0,1,1)]

def test_blocks_partition_exactly_once():
    b=blocks(10,10,3,7)
    assert len(b)==21
    covered=[0]*100
    for ro,co,h,w in b:
        assert h>=0 and w>=0
        for r in range(ro,ro+h):
            for c in range(co,co+w):
                covered[r*10+c]+=1
    assert set(covered)=={1}

def test_blocks_row_major_order():
    b=blocks(4,4,2,3)
    assert b==[(0,0,2,2),(0,2,2,1),(0,3,2,1),(2,0,2,2),(2,2,2,1),(2,3,2,1)]

def test_invalid_parts_and_index():
    with pytest.raises(ValueError):
        split(10,0,0)
    with pytest.raises(ValueError):
        split(10,3,3)
    with pytest.raises(ValueError):
        split(10,3,-1)
