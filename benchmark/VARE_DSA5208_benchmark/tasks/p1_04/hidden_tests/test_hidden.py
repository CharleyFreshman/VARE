import pytest
from task_impl import resume_plan
def test_hash_and_unknown():
    with pytest.raises(ValueError):resume_plan({'source_sha256':'a','completed_modules':[]},'b',['a'])
    with pytest.raises(ValueError):resume_plan({'source_sha256':'a','completed_modules':['x']},'a',['a'])
    assert resume_plan({'source_sha256':'a','completed_modules':['a','b']},'a',['a','b'])==[]
