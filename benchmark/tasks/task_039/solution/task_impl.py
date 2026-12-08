def verify_events(events):
    """检查每个key的baseline、source_write_v1、client_read_v1、dependent_write_v2严格按monotonic_ns递增；缺事件、重复阶段、时间戳重复均拒绝。不同key可以交错。返回已验证key数。"""
    by_key={}
    for e in events:
        if e.get('kind') not in ('baseline','operation'): continue
        by_key.setdefault(e['key'],[]).append(e)
    for key, group in by_key.items():
        stages={}
        for e in group:
            stage='baseline' if e['kind']=='baseline' else e.get('stage')
            if stage in stages: raise ValueError('duplicate stage')
            stages[stage]=e['monotonic_ns']
        required=['baseline','source_write_v1','client_read_v1','dependent_write_v2']
        if not all(x in stages for x in required): raise ValueError('missing stage')
        times=[stages[x] for x in required]
        if any(a>=b for a,b in zip(times,times[1:])): raise ValueError('out of order')
    return len(by_key)
