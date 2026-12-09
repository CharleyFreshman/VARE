from task_impl import build_api_rows
import random

def test_self_loop():
    r,s=build_api_rows(['1 1']);assert r==[{'user_id':'1','followers':1,'followees':1}]

def test_unicode_invalid():
    r,s=build_api_rows(['１ 2','1 2']);assert s['invalid_lines']==1

def test_leading_zeros():
    r,s=build_api_rows(['01 1']);assert len(r)==2

def test_reciprocal():
    r,s=build_api_rows(['1 2','2 1']);assert all(x['followers']==x['followees']==1 for x in r)

def test_randomized_invariants():
    rng=random.Random(1);e=[f'{rng.randrange(15)} {rng.randrange(15)}' for _ in range(300)];r,s=build_api_rows(e)
    assert sum(x['followers'] for x in r)==sum(x['followees'] for x in r)==s['distinct_edges']

def test_invalid_three_tokens():
    r,s=build_api_rows(['1 2 3']);assert r==[] and s['invalid_lines']==1

def test_duplicate_edge_removed_from_counts():
    rows, summary = build_api_rows(['1 2', '1 2', '1 2', '2 3'])
    assert summary['distinct_edges'] == 2
    assert summary['duplicates_removed'] == 2
    assert sum(x['followers'] for x in rows) == 2
    assert sum(x['followees'] for x in rows) == 2
