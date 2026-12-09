from task_impl import load_stats,get_user
import pytest

def write(d,name,text):
    d.mkdir(exist_ok=True);(d/name).write_text(text)

def test_two_parts(tmp_path):
    write(tmp_path,'part-000.csv','user_id,followers,followees\n1,2,3\n')
    write(tmp_path,'part-001.csv','user_id,followers,followees\n2,4,5\n')
    assert len(load_stats(tmp_path))==2

def test_get_user(tmp_path):
    write(tmp_path,'part-0.csv','user_id,followers,followees\n01,2,3\n')
    assert get_user(load_stats(tmp_path),'01')=={'user_id':'01','followers':2,'followees':3}

def test_missing_user(tmp_path):
    with pytest.raises(KeyError):get_user({'1':{}},'2')

def test_conflicting_duplicate(tmp_path):
    write(tmp_path,'part-0.csv','user_id,followers,followees\n1,2,3\n1,4,3\n')
    with pytest.raises(ValueError):load_stats(tmp_path)

def test_negative(tmp_path):
    write(tmp_path,'part-0.csv','user_id,followers,followees\n1,-1,3\n')
    with pytest.raises(ValueError):load_stats(tmp_path)
