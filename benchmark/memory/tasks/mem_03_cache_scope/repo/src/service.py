def analyse(cache, tenant, datasource_id, version, rows, now, compute):
    cached = cache.get(tenant, datasource_id, version, now)
    if cached is not None:
        return cached
    value = compute(rows)
    cache.put(tenant, datasource_id, version, value, now)
    return value
