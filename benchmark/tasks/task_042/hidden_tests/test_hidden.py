import pytest
from task_impl import resume_plan

def test_hash_mismatch_always_rejected():
    with pytest.raises(ValueError,match='source mismatch'):
        resume_plan({'source_sha256':'a','completed_modules':[]},'b',['a','b'])
    with pytest.raises(ValueError,match='source mismatch'):
        resume_plan({'source_sha256':'a','completed_modules':['a']},'bb',['a','b'])

def test_hash_match_allows_resume():
    assert resume_plan({'source_sha256':'a','completed_modules':['a']},'a',['a','b'])==['b']

def test_unknown_completed_module_rejected():
    with pytest.raises(ValueError,match='unknown completed module'):
        resume_plan({'source_sha256':'a','completed_modules':['ghost']},'a',['a','b'])
    with pytest.raises(ValueError,match='unknown completed module'):
        resume_plan({'source_sha256':'a','completed_modules':['a','x']},'a',['a','b'])

def test_order_preserved_not_sorted():
    assert resume_plan({'source_sha256':'h','completed_modules':['a']},'h',['c','a','b'])==['c','b']
    assert resume_plan({'source_sha256':'h','completed_modules':['c']},'h',['b','c','a'])==['b','a']

def test_missing_completed_modules_means_nothing_done():
    modules=['a','b']
    out=resume_plan({'source_sha256':'h'},'h',modules)
    assert out==['a','b'] and out is not modules
    assert modules==['a','b']

def test_missing_source_hash_key_raises_keyerror():
    with pytest.raises(KeyError): resume_plan({'completed_modules':[]},'h',['a'])

def test_all_completed_returns_empty_and_hash_checked_first():
    assert resume_plan({'source_sha256':'h','completed_modules':['a','b']},'h',['a','b'])==[]
    with pytest.raises(ValueError):
        resume_plan({'source_sha256':'h','completed_modules':['b']},'other',['a','b'])
