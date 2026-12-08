from task_impl import life_step
def test_block():
    assert life_step([[0,0,0,0],[0,1,1,0],[0,1,1,0],[0,0,0,0]])==[[0,0,0,0],[0,1,1,0],[0,1,1,0],[0,0,0,0]]
