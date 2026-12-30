def resolve(theme_cache, app, stage, build, rows, now, parse):
    cached = theme_cache.get(app, stage, build, now)
    if cached:
        return cached
    value = parse(rows)
    theme_cache.put(app, stage, build, value, now)
    return value
