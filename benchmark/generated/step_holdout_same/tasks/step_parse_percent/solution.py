def parse_percent(s):
    if not isinstance(s, str) or not s.strip().endswith('%'):
        return None
    try:
        return float(s.strip()[:-1]) / 100
    except ValueError:
        return None
