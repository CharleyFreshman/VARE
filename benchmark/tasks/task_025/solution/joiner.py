def _valid(value):
    return value is not None and value != ""


def inner_join(left, right, key):
    index = {}
    for row in right:
        value = row.get(key)
        if not _valid(value):
            continue
        index.setdefault(value, []).append(row)
    out = []
    for lrow in left:
        value = lrow.get(key)
        if not _valid(value):
            continue
        for rrow in index.get(value, []):
            merged = dict(lrow)
            for name, val in rrow.items():
                if name in merged and name != key:
                    merged[f"{name}_r"] = val
                else:
                    merged[name] = val
            out.append(merged)
    return out
