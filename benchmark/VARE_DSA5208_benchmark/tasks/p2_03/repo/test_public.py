from task_impl import monotone_curve
def test_sorted():
    assert monotone_curve([2,1],[.2,.8])==[(1,.8),(2,.2)]
