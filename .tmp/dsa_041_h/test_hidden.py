import pytest
from task_impl import summarize

K=('WFR','NORMAL','ONE','ALL')

def row(outcome,**kw):
    r=dict(model='wfr',scenario='normal',read_cl='one',write_cl='all',outcome=outcome)
    r.update(kw); return r

def test_only_unavailable_is_full_failure():
    assert summarize([row('UNAVAILABLE')])[K]['availability_failure_rate']==1.0
    assert summarize([row('UNAVAILABLE'),row('UNAVAILABLE')])[K]['trials']==2
    assert summarize([row('UNAVAILABLE'),row('UNAVAILABLE')])[K]['availability_failure_rate']==1.0

def test_timeout_plus_unavailable_ratio():
    g=summarize([row('TIMEOUT'),row('UNAVAILABLE'),row('PASS'),row('VIOLATION')])[K]
    assert g['availability_failure_rate']==pytest.approx(0.5)
    assert (g['timeouts'],g['violations'],g['trials'])==(1,1,4)

def test_timeouts_count_only_timeout_outcome():
    g=summarize([row('TIMEOUT'),row('UNAVAILABLE'),row('UNAVAILABLE')])[K]
    assert g['timeouts']==1 and g['trials']==3
    assert g['availability_failure_rate']==pytest.approx(1.0)

def test_outcome_match_is_case_sensitive():
    g=summarize([row('timeout'),row('pass')])[K]
    assert (g['timeouts'],g['violations'])==(0,0)
    assert g['availability_failure_rate']==0.0

def test_group_keys_stringified_and_uppercased():
    rows=[row('PASS',read_cl=1,write_cl=None)]
    assert set(summarize(rows))=={('WFR','NORMAL','1','NONE')}

def test_empty_rows_and_single_pass():
    assert summarize([])=={}
    g=summarize([row('PASS')])[K]
    assert g=={'trials':1,'timeouts':0,'violations':0,'availability_failure_rate':0.0}

def test_groups_counted_independently():
    rows=[row('UNAVAILABLE'),row('PASS'),row('TIMEOUT',scenario='partition'),row('PASS',scenario='partition')]
    r=summarize(rows)
    assert r[K]['availability_failure_rate']==0.5
    assert r[('WFR','PARTITION','ONE','ALL')]['availability_failure_rate']==0.5
