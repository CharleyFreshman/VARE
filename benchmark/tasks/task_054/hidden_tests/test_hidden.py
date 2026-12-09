from task_impl import load_stats
import pytest

def put(d,s):
    (d/'part-0.csv').write_text(s)

def test_missing_columns(tmp_path):
    put(tmp_path,'user_id,followers\n1,2\n')
    with pytest.raises(ValueError):load_stats(tmp_path)

def test_header_only(tmp_path):
    put(tmp_path,'user_id,followers,followees\n')
    with pytest.raises(ValueError):load_stats(tmp_path)

def test_identical_duplicates(tmp_path):
    put(tmp_path,'user_id,followers,followees\n1,2,3\n1,2,3\n')
    assert len(load_stats(tmp_path))==1

def test_invalid_count(tmp_path):
    put(tmp_path,'user_id,followers,followees\n1,nan,2\n')
    with pytest.raises(ValueError):load_stats(tmp_path)

def test_empty_directory(tmp_path):
    with pytest.raises(ValueError):load_stats(tmp_path)

def test_extra_column(tmp_path):
    put(tmp_path,'user_id,followers,followees,extra\n1,2,3,yes\n')
    assert load_stats(tmp_path)['1']['followers']==2

def test_negative_count_rejected(tmp_path):
    put(tmp_path,'user_id,followers,followees\n1,-1,2\n')
    with pytest.raises(ValueError):load_stats(tmp_path)

def test_conflicting_duplicate_rejected(tmp_path):
    put(tmp_path,'user_id,followers,followees\n1,2,3\n1,2,4\n')
    with pytest.raises(ValueError):load_stats(tmp_path)
