class Cache:
    def __init__(self, ttl=60.0):
        self.ttl = ttl
        self._store = {}

    def key(self, tenant, datasource_id, version):
        return (tenant, datasource_id, version)

    def get(self, tenant, datasource_id, version, now):
        item = self._store.get(self.key(tenant, datasource_id, version))
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        return value

    def put(self, tenant, datasource_id, version, value, now):
        self._store[self.key(tenant, datasource_id, version)] = (value, now)
        return value
