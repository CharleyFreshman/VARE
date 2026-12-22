def get_or(d, key, default):
    cur = d
    for part in key.split('.'):
        if not isinstance(cur, dict) or part not in cur or cur[part] is None:
            return default
        cur = cur[part]
    return cur
