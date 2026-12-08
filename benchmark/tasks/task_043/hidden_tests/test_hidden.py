from datetime import datetime,timedelta,timezone
from task_impl import future_rain

T0=datetime(2026,1,1,tzinfo=timezone.utc)

def series(values,station='s',start=T0):
    return [(station,start+timedelta(minutes=5*i),float(v)) for i,v in enumerate(values)]

def test_single_label_for_one_full_window():
    assert future_rain(series(range(7)))==[('s',8,21.0)]

def test_contiguous_window_from_every_start():
    out=future_rain(series([1]*13))
    assert out==[('s',8,6.0)]*7

def test_gap_blocks_every_window_using_it():
    rows=series(range(7))
    assert future_rain([r for i,r in enumerate(rows) if i!=2])==[]
    assert future_rain(rows[:6])==[]

def test_steps_parameter():
    assert future_rain(series(range(7)),steps=1)==[('s',8,1.0),('s',8,2.0),('s',8,3.0),('s',8,4.0),('s',8,5.0),('s',8,6.0)]
    assert future_rain(series(range(7)),steps=3)==[('s',8,6.0),('s',8,9.0),('s',8,12.0),('s',8,15.0)]

def test_stations_sorted_and_local_hour_from_current_ts():
    start=datetime(2026,1,1,16,45,tzinfo=timezone.utc)
    rows=series(range(7),station='b',start=start)+series(range(1,8),station='a',start=start)
    rows+=series(range(7),station='c',start=start+timedelta(minutes=15))
    assert future_rain(rows)==[('a',0,27.0),('b',0,21.0),('c',1,21.0)]

def test_duplicate_timestamp_last_value_wins():
    rows=series(range(7))+[('s',T0+timedelta(minutes=25),100.0)]
    assert future_rain(rows)==[('s',8,116.0)]

def test_input_order_irrelevant():
    rows=series(range(7))
    assert future_rain(list(reversed(rows)))==future_rain(rows)

def test_empty_input():
    assert future_rain([])==[]
