from task_impl import resume_plan
def test_resume():
    assert resume_plan({'source_sha256':'abc','completed_modules':['a']},'abc',['a','b'])==['b']
