def parse_bool(v):
    s = str(v).strip().lower()
    return s in {'1', 'true', 'yes'}
