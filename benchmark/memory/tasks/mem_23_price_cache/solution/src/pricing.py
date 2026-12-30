def price_rows(price_store, seller, sku_feed, price_ver, rows, now, compute):
    cached = price_store.get(seller, sku_feed, price_ver, now)
    if cached is not None:
        return cached
    value = compute(rows)
    price_store.put(seller, sku_feed, price_ver, value, now)
    return value
