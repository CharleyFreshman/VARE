from datetime import datetime,timedelta,timezone
from task_impl import future_rain
def test_no_current_or_gap():
    t=datetime(2026,1,1,23,45,tzinfo=timezone.utc)
    rows=[('s',t+timedelta(minutes=5*i),float(i)) for i in range(7)]
    assert future_rain(rows)==[('s',7,21.0)]
    assert future_rain(rows[:-1])==[]
