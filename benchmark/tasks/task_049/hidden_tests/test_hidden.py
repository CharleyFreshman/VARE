import pytest
from task_impl import neighbours

DIRS=('N','S','W','E','NW','NE','SW','SE')

def test_always_eight_directions():
    for rows,cols in ((1,1),(1,5),(5,1),(2,2),(3,4),(4,3)):
        for rank in range(rows*cols):
            n=neighbours(rows,cols,rank)
            assert set(n)==set(DIRS)

def test_single_row_ring():
    assert neighbours(1,3,0)=={'N':0,'S':0,'W':2,'E':1,'NW':2,'NE':1,'SW':2,'SE':1}

def test_single_column_ring():
    assert neighbours(2,1,1)=={'N':0,'S':0,'W':1,'E':1,'NW':0,'NE':0,'SW':0,'SE':0}

def test_2x3_all_ranks():
    expect=[{'N':3,'S':3,'W':2,'E':1,'NW':5,'NE':4,'SW':5,'SE':4},
            {'N':4,'S':4,'W':0,'E':2,'NW':3,'NE':5,'SW':3,'SE':5},
            {'N':5,'S':5,'W':1,'E':0,'NW':4,'NE':3,'SW':4,'SE':3},
            {'N':0,'S':0,'W':5,'E':4,'NW':2,'NE':1,'SW':2,'SE':1},
            {'N':1,'S':1,'W':3,'E':5,'NW':0,'NE':2,'SW':0,'SE':2},
            {'N':2,'S':2,'W':4,'E':3,'NW':1,'NE':0,'SW':1,'SE':0}]
    assert [neighbours(2,3,r) for r in range(6)]==expect

def test_3x4_corner():
    assert neighbours(3,4,5)=={'N':1,'S':9,'W':4,'E':6,'NW':0,'NE':2,'SW':8,'SE':10}

def test_duplicate_ranks_not_collapsed():
    n=neighbours(1,2,0)
    assert n['N']==n['S']==0 and n['W']==n['E']==1 and n['NW']==n['SW']==1

def test_invalid_shape_and_rank():
    with pytest.raises(ValueError):
        neighbours(0,1,0)
    with pytest.raises(ValueError):
        neighbours(1,0,0)
    with pytest.raises(ValueError):
        neighbours(3,3,9)
    with pytest.raises(ValueError):
        neighbours(3,3,-1)
