def inner_join(left, right, key):
    index = {row[key]: row for row in right}
    return [{**lrow, **rrow} for lrow in left if lrow[key] in index]
