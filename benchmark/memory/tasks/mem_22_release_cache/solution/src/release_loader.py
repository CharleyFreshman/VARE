def hydrate(release_cache, service, cluster, tag, rows, now, parse):
    cached = release_cache.get(service, cluster, tag, now)
    if cached is not None:
        return cached
    value = parse(rows)
    release_cache.put(service, cluster, tag, value, now)
    return value
