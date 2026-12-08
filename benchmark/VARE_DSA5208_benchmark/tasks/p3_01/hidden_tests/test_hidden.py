from task_impl import life_step
def test_small():
    assert life_step([[1]])==[[0]]
    assert life_step([[1,0]])==[[1,0]]
    assert life_step([[1,1],[0,0]])==[[1,1],[0,0]]
