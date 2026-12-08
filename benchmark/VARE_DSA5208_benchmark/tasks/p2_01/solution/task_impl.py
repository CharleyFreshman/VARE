from datetime import timedelta,timezone
def future_rain(rows,steps=6):
    """输入[(station_id, aware_utc_datetime, rain_mm)]，对每站每时刻仅当未来6个连续5分钟读数齐全时返回(station,local_hour,total)；禁止使用当前时刻。"""
    by={}
    for station,t,rain in rows:by.setdefault(station,{})[t]=rain
    out=[]
    for station,values in by.items():
        for t in sorted(values):
            future=[t+timedelta(minutes=5*i) for i in range(1,steps+1)]
            if all(x in values for x in future):
                out.append((station,t.astimezone(timezone(timedelta(hours=8))).hour,sum(values[x] for x in future)))
    return sorted(out,key=lambda x:(x[0],x[1],x[2]))
