def dict_chain(d, keys, default):
    for k in keys:
        d = d[k]
    return d
