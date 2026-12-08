from task_impl import clean_rows

def test_same_station_and_timestamp_deduplicated():
    rows=[dict(station_id='a',timestamp=1,rain=0.0),dict(station_id='a',timestamp=1,rain=5.0)]
    r,q=clean_rows(rows)
    assert len(r)==1 and r[0]['rain']==0.0
    assert q=={'invalid':0,'duplicate':1}

def test_same_timestamp_different_stations_both_kept():
    rows=[dict(station_id='a',timestamp=1,rain=0.0),dict(station_id='b',timestamp=1,rain=2.0),
          dict(station_id='a',timestamp=1,rain=9.0)]
    r,q=clean_rows(rows)
    assert [(x['station_id'],x['timestamp']) for x in r]==[('a',1),('b',1)]
    assert q=={'invalid':0,'duplicate':1}

def test_invalid_rows_dropped_and_order_kept():
    rows=[dict(station_id='a',timestamp=1,rain=1.0),
          dict(station_id='',timestamp=1,rain=1.0),
          dict(station_id='a',timestamp=None,rain=1.0),
          dict(station_id='a',timestamp=2,rain=-0.5),
          dict(station_id='a',timestamp=3,rain='5'),
          dict(station_id='a',timestamp=4,rain=0)]
    r,q=clean_rows(rows)
    assert [(x['station_id'],x['timestamp'],x['rain']) for x in r]==[('a',1,1.0),('a',4,0)]
    assert q=={'invalid':4,'duplicate':0}
