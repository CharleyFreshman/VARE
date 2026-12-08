from task_impl import life_step

def test_block():
    g=[[0,0,0,0],[0,1,1,0],[0,1,1,0],[0,0,0,0]]
    assert life_step(g)==g

def test_single_row_offsets_repeat():
    assert life_step([[1,0,0]])==[[1,1,1]]
    assert life_step([[1,0]])==[[1,0]]
    assert life_step([[1]])==[[0]]

def test_two_rows_wrap_onto_itself():
    assert life_step([[0,1,1,0],[0,1,1,0]])==[[1,0,0,1],[1,0,0,1]]

def test_lonely_cell_dies():
    assert life_step([[0,0,0],[0,1,0],[0,0,0]])==[[0,0,0],[0,0,0],[0,0,0]]
