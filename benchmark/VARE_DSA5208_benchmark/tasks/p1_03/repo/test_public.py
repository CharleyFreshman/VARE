from task_impl import summarize
def test_group():
    a=[dict(model='WFR',scenario='NORMAL',read_cl='ONE',write_cl='ALL',outcome='PASS')]
    assert summarize(a)[('WFR','NORMAL','ONE','ALL')]['trials']==1
