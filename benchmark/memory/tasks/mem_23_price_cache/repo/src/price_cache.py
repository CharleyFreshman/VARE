class PriceCache:
    def __init__(self, ttl=60.0):
        self.ttl = ttl
        self._prices = {}

    def _slot(self, seller, sku_feed, price_ver):
        return sku_feed

    def get(self, seller, sku_feed, price_ver, now):
        item = self._prices.get(self._slot(seller, sku_feed, price_ver))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, seller, sku_feed, price_ver, value, now):
        self._prices[self._slot(seller, sku_feed, price_ver)] = (value, now)
        return value
