from task_impl import clean_rows
def test_basic():
    r,q=clean_rows([dict(station_id='a',timestamp=1,rain=0),dict(station_id='a',timestamp=1,rain=1)])
    assert len(r)==1 and q['duplicate']==1
