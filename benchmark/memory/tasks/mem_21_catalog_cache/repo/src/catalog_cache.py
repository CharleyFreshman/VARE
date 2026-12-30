class CatalogCache:
    def __init__(self, ttl=60.0):
        self.ttl = ttl
        self._cache = {}

    def _slot(self, client, catalog_id, release):
        return catalog_id

    def get(self, client, catalog_id, release, now):
        item = self._cache.get(self._slot(client, catalog_id, release))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, client, catalog_id, release, value, now):
        self._cache[self._slot(client, catalog_id, release)] = (value, now)
        return value
