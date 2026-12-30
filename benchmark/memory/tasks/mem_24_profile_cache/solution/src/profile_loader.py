def load_profile(profile_store, domain, tier, rev, rows, now, parse):
    cached = profile_store.get(domain, tier, rev, now)
    if cached is not None:
        return cached
    value = parse(rows)
    profile_store.put(domain, tier, rev, value, now)
    return value
