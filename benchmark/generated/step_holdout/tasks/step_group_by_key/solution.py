def group_by_key(pairs):
    out = {}
    for k, v in pairs:
        out.setdefault(k, []).append(v)
    return out
