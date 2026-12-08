def clean_rows(rows):
    """输入字典列表，station_id、timestamp、rain必填；rain非负；按(station_id,timestamp)去重，保留首次有效记录，输出清洗列表和QA计数。"""
    result=[];seen=set();qa={'invalid':0,'duplicate':0}
    for row in rows:
        station=row.get('station_id');ts=row.get('timestamp');rain=row.get('rain')
        if not station or ts is None or not isinstance(rain,(int,float)) or rain<0:
            qa['invalid']+=1;continue
        key=(station,ts)
        if key in seen:qa['duplicate']+=1;continue
        seen.add(key);result.append(dict(row))
    return result,qa
