def summarize_catalog(catalog_store, client, catalog_id, release, rows, now, compute):
    cached = catalog_store.get(client, catalog_id, release, now)
    if cached is not None:
        return cached
    value = compute(rows)
    catalog_store.put(client, catalog_id, release, value, now)
    return value
