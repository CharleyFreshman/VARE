from task_impl import life_step

def test_blinker_on_5x5():
    g=[[0,0,0,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,0,0,0]]
    assert life_step(g)==[[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[0,0,0,0,0],[0,0,0,0,0]]

def test_two_by_four_block_edges():
    assert life_step([[0,1,1,0],[0,1,1,0]])==[[1,0,0,1],[1,0,0,1]]

def test_1xN_multiplicity():
    assert life_step([[1,0,0]])==[[1,1,1]]
    assert life_step([[1,0]])==[[1,0]]
    assert life_step([[1,1,0]])==[[0,0,0]]

def test_1x1_self_counts_eight():
    assert life_step([[1]])==[[0]]
    assert life_step([[0]])==[[0]]

def test_diagonal_pair_dies():
    assert life_step([[1,0],[0,1]])==[[0,0],[0,0]]

def test_2x3_pattern():
    assert life_step([[1,1,0],[0,1,0]])==[[1,1,0],[0,0,0]]

def test_shape_type_and_no_mutation():
    g=[[0,1,1,0],[0,1,1,0]]
    keep=[r[:] for r in g]
    out=life_step(g)
    assert g==keep
    assert [len(r) for r in out]==[4,4]
    assert all(type(v) is int for r in out for v in r)
