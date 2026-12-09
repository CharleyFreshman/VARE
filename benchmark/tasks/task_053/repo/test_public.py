from task_impl import publish
import json,csv,pytest

def test_success(tmp_path):
    p=publish(tmp_path,'run1',[{'user_id':'1','followers':2,'followees':3}],{'distinct_edges':3})
    assert json.loads((p/'manifest.json').read_text())['status']=='complete'

def test_csv_schema(tmp_path):
    p=publish(tmp_path,'run1',[],{})
    assert (p/'stats.csv').read_text().strip()=='user_id,followers,followees'

def test_after_stats_atomic(tmp_path):
    with pytest.raises(RuntimeError):publish(tmp_path,'run1',[],{},'after_stats')
    assert not (tmp_path/'run1').exists()

def test_after_summary_atomic(tmp_path):
    with pytest.raises(RuntimeError):publish(tmp_path,'run1',[],{},'after_summary')
    assert not (tmp_path/'run1').exists()

def test_duplicate_rejected(tmp_path):
    publish(tmp_path,'run1',[],{})
    with pytest.raises(FileExistsError):publish(tmp_path,'run1',[],{})
