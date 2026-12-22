def summarize(records):
    total = 0
    for r in records:
        v = r.get('v')
        total += v if v is not None else 0
    return {'n': len(records), 'sum': total}
