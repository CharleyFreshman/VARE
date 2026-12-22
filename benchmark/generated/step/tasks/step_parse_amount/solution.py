def parse_amount(s):
    if not isinstance(s, str):
        return None
    t = s.strip().replace('$', '').replace(',', '').replace('%', '')
    if not t:
        return None
    neg = t.startswith('(') and t.endswith(')')
    if neg:
        t = t[1:-1]
    try:
        v = float(t)
    except ValueError:
        return None
    return -v if neg else v
