import pytest
from task_impl import resume_plan

def test_skips_completed_and_keeps_order():
    m={'source_sha256':'abc','completed_modules':['b']}
    assert resume_plan(m,'abc',['a','b','c'])==['a','c']
    assert resume_plan({'source_sha256':'abc','completed_modules':['a','b','c']},'abc',['a','b','c'])==[]

def test_source_hash_mismatch_rejected():
    with pytest.raises(ValueError): resume_plan({'source_sha256':'abc','completed_modules':[]},'def',['a'])
    with pytest.raises(ValueError): resume_plan({'source_sha256':'abc'},'',['a'])

def test_unknown_completed_module_and_missing_key():
    with pytest.raises(ValueError): resume_plan({'source_sha256':'a','completed_modules':['x']},'a',['a'])
    with pytest.raises(KeyError): resume_plan({'completed_modules':[]},'a',['a'])
    assert resume_plan({'source_sha256':'a'},'a',['a','b'])==['a','b']
