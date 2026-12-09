from task_impl import publish
import json,pytest

def test_old_run_untouched_on_failure(tmp_path):
    p=publish(tmp_path,'old',[],{'a':1});before=(p/'summary.json').read_bytes()
    with pytest.raises(RuntimeError):publish(tmp_path,'new',[],{'b':2},'after_stats')
    assert (p/'summary.json').read_bytes()==before and not (tmp_path/'new').exists()

def test_no_pending_left(tmp_path):
    with pytest.raises(RuntimeError):publish(tmp_path,'x',[],{},'after_summary')
    assert not list(tmp_path.glob('.pending-*'))

def test_no_path_traversal(tmp_path):
    with pytest.raises(ValueError):publish(tmp_path,'../escape',[],{})

def test_empty_id(tmp_path):
    with pytest.raises(ValueError):publish(tmp_path,'',[],{})

def test_multiple_runs(tmp_path):
    publish(tmp_path,'a',[],{});publish(tmp_path,'b',[],{})
    assert sorted(x.name for x in tmp_path.iterdir())==['a','b']
