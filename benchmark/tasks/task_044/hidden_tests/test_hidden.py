from task_impl import clean_rows

def keys(rows):
    return [(x['station_id'],x['timestamp']) for x in rows]

def test_cross_station_timestamps_are_not_duplicates():
    rows=[dict(station_id='a',timestamp=1,rain=1.0),dict(station_id='b',timestamp=1,rain=2.0),
          dict(station_id='c',timestamp=2,rain=3.0)]
    r,q=clean_rows(rows)
    assert keys(r)==[('a',1),('b',1),('c',2)]
    assert q=={'invalid':0,'duplicate':0}

def test_duplicates_counted_per_key():
    rows=[dict(station_id='a',timestamp=1,rain=1.0)]*3+[dict(station_id='b',timestamp=1,rain=2.0)]*2
    r,q=clean_rows(rows)
    assert keys(r)==[('a',1),('b',1)]
    assert q=={'invalid':0,'duplicate':3}

def test_invalid_rows_never_count_as_duplicates():
    rows=[dict(station_id='a',timestamp=1,rain=-1.0),
          dict(station_id='a',timestamp=1,rain=1.0),
          dict(station_id='a',timestamp=1,rain=-2.0)]
    r,q=clean_rows(rows)
    assert keys(r)==[('a',1)] and q=={'invalid':2,'duplicate':0}

def test_falsy_station_and_bad_rain_are_invalid():
    rows=[dict(station_id=0,timestamp=1,rain=1.0),
          dict(station_id=None,timestamp=1,rain=1.0),
          dict(station_id='a',timestamp=1,rain=5),
          dict(station_id='a',timestamp=1),
          dict(station_id='a',timestamp=1,rain=None)]
    r,q=clean_rows(rows)
    assert keys(r)==[('a',1)] and q=={'invalid':4,'duplicate':0}

def test_output_keeps_first_occurrence_order():
    rows=[dict(station_id='b',timestamp=2,rain=1.0),dict(station_id='a',timestamp=2,rain=1.0),
          dict(station_id='b',timestamp=2,rain=9.0),dict(station_id='a',timestamp=1,rain=1.0)]
    r,q=clean_rows(rows)
    assert keys(r)==[('b',2),('a',2),('a',1)] and q=={'invalid':0,'duplicate':1}

def test_output_rows_are_copies():
    row=dict(station_id='a',timestamp=1,rain=1.0)
    r,_=clean_rows([row])
    r[0]['rain']=99.0
    assert row['rain']==1.0

def test_empty_input():
    assert clean_rows([])==([],{'invalid':0,'duplicate':0})
