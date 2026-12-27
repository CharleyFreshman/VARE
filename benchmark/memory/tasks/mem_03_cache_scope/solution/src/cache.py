from collections import OrderedDict


class Cache:
    def __init__(self, ttl=60.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._store = OrderedDict()

    def key(self, tenant, datasource_id, version):
        return (tenant, datasource_id, version)

    def get(self, tenant, datasource_id, version, now):
        key = self.key(tenant, datasource_id, version)
        item = self._store.get(key)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._store.move_to_end(key)
        return value

    def put(self, tenant, datasource_id, version, value, now):
        key = self.key(tenant, datasource_id, version)
        self._store[key] = (value, now)
        self._store.move_to_end(key)
        self._evict(now)
        return value

    def _evict(self, now):
        if self.max_entries is None:
            return
        while len(self._store) > self.max_entries:
            victim = None
            for key, (_, stamp) in self._store.items():
                if now - stamp > self.ttl:
                    victim = key
                    break
            if victim is None:
                victim = next(iter(self._store))
            del self._store[victim]

    def invalidate(self, tenant, datasource_id):
        doomed = [k for k in self._store if k[0] == tenant and k[1] == datasource_id]
        for key in doomed:
            del self._store[key]
        return len(doomed)
