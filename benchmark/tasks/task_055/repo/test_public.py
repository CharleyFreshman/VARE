from task_impl import build_api_rows

def test_basic_pipeline():
    r,s=build_api_rows(['1 2','1 2','2 3','bad'])
    assert r==[{'user_id':'1','followers':0,'followees':1},{'user_id':'2','followers':1,'followees':1},{'user_id':'3','followers':1,'followees':0}]

def test_summary_counts():
    r,s=build_api_rows(['1 2','1 2','bad'])
    assert (s['total_lines'],s['valid_lines'],s['invalid_lines'],s['duplicates_removed'],s['distinct_edges'],s['distinct_users'])==(3,2,1,1,1,2)

def test_empty():
    r,s=build_api_rows([]);assert r==[] and s['distinct_edges']==0

def test_sorted_ids():
    r,s=build_api_rows(['9 2','1 9']);assert [x['user_id'] for x in r]==['1','2','9']

def test_invariants():
    r,s=build_api_rows(['1 2','2 3']);assert s['sum_followers_eq_edges'] and s['sum_followees_eq_edges']
