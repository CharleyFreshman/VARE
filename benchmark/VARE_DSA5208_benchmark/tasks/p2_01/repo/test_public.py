from datetime import datetime,timedelta,timezone
from task_impl import future_rain
def test_future():
    t=datetime(2026,1,1,tzinfo=timezone.utc)
    rows=[('s',t+timedelta(minutes=5*i),float(i)) for i in range(7)]
    assert future_rain(rows)==[('s',8,21.0)]
