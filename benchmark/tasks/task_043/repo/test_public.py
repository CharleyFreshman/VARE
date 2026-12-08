from datetime import datetime,timedelta,timezone
from task_impl import future_rain

T0=datetime(2026,1,1,tzinfo=timezone.utc)

def series(values,station='s',start=T0):
    return [(station,start+timedelta(minutes=5*i),float(v)) for i,v in enumerate(values)]

def test_window_uses_only_future_readings():
    assert future_rain(series(range(7)))==[('s',8,21.0)]

def test_gap_or_short_history_yields_nothing():
    rows=series(range(7))
    assert future_rain(rows[:6])==[]
    assert future_rain([r for i,r in enumerate(rows) if i!=4])==[]

def test_steps_parameter_and_sorting():
    out=future_rain(series(range(7)),steps=2)
    assert out==[('s',8,3.0),('s',8,5.0),('s',8,7.0),('s',8,9.0),('s',8,11.0)]
    assert future_rain([])==[]
