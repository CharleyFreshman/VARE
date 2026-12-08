import pytest
from task_impl import neighbours

def test_2x2():
    n=neighbours(2,2,0);assert n['N']==2 and n['S']==2 and n['W']==1

def test_single_row_keeps_all_directions():
    assert neighbours(1,2,0)=={'N':0,'S':0,'W':1,'E':1,'NW':1,'NE':1,'SW':1,'SE':1}

def test_single_cell_maps_every_direction_to_zero():
    assert neighbours(1,1,0)=={d:0 for d in ('N','S','W','E','NW','NE','SW','SE')}

def test_invalid_shape_and_rank():
    for args in ((0,2,0),(2,0,0),(2,2,4),(2,2,-1)):
        with pytest.raises(ValueError):
            neighbours(*args)
