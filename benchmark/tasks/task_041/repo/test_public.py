import pytest
from task_impl import summarize

def row(outcome,**kw):
    r=dict(model='wfr',scenario='normal',read_cl='one',write_cl='all',outcome=outcome)
    r.update(kw); return r

def test_single_group_counts():
    g=summarize([row('PASS'),row('VIOLATION'),row('TIMEOUT'),row('PASS')])[('WFR','NORMAL','ONE','ALL')]
    assert g['trials']==4 and g['timeouts']==1 and g['violations']==1
    assert g['availability_failure_rate']==pytest.approx(0.25)

def test_unavailable_counts_toward_availability():
    g=summarize([row('UNAVAILABLE'),row('TIMEOUT'),row('PASS')])[('WFR','NORMAL','ONE','ALL')]
    assert g['timeouts']==1
    assert g['availability_failure_rate']==pytest.approx(2/3)
    g=summarize([row('UNAVAILABLE')])[('WFR','NORMAL','ONE','ALL')]
    assert g['availability_failure_rate']==1.0

def test_groups_are_separate_and_keys_normalized():
    rows=[row('PASS'),row('PASS',scenario='partition'),row('TIMEOUT',read_cl='quorum'),row('PASS',model='wfr-ryow')]
    assert set(summarize(rows))=={
        ('WFR','NORMAL','ONE','ALL'),
        ('WFR','PARTITION','ONE','ALL'),
        ('WFR','NORMAL','QUORUM','ALL'),
        ('WFR-RYOW','NORMAL','ONE','ALL'),
    }
    assert summarize([])=={}
