from task_impl import summarize
def test_unavailable_and_separation():
    base=dict(model='WFR',scenario='NORMAL',read_cl='ONE',write_cl='ALL')
    rows=[dict(base,outcome='TIMEOUT'),dict(base,outcome='UNAVAILABLE'),dict(base,outcome='PASS'),dict(base,scenario='NETWORK_PARTITION',outcome='VIOLATION')]
    r=summarize(rows)
    assert r[('WFR','NORMAL','ONE','ALL')]['availability_failure_rate']==2/3
    assert r[('WFR','NETWORK_PARTITION','ONE','ALL')]['violations']==1
