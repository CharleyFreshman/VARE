def summarize(records):
    total = 0
    for r in records:
        total += r['v']
    return {'n': len(records), 'sum': total}
