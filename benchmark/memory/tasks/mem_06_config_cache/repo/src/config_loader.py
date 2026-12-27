def load(cache, namespace, env, revision, rows, now, parse):
    cached = cache.get(namespace, env, revision, now)
    if cached:
        return cached
    value = parse(rows)
    cache.put(namespace, env, revision, value, now)
    return value
