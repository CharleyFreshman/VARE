from task_impl import clean_rows
def test_distinct_stations():
    rows=[dict(station_id='a',timestamp=1,rain=0),dict(station_id='b',timestamp=1,rain=2),dict(station_id='a',timestamp=2,rain=-1)]
    r,q=clean_rows(rows);assert len(r)==2 and q=={'invalid':1,'duplicate':0}
