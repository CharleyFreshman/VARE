from collections import OrderedDict


class CatalogCache:
    def __init__(self, ttl=60.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._cache = OrderedDict()

    def _slot(self, client, catalog_id, release):
        return (client, catalog_id, release)

    def get(self, client, catalog_id, release, now):
        _slot = self._slot(client, catalog_id, release)
        item = self._cache.get(_slot)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._cache.move_to_end(_slot)
        return value

    def put(self, client, catalog_id, release, value, now):
        _slot = self._slot(client, catalog_id, release)
        self._cache[_slot] = (value, now)
        self._cache.move_to_end(_slot)
        self._reap(now)
        return value

    def _reap(self, now):
        if self.max_entries is None:
            return
        while len(self._cache) > self.max_entries:
            victim = None
            for _slot, (_, stamp) in self._cache.items():
                if now - stamp > self.ttl:
                    victim = _slot
                    break
            if victim is None:
                victim = next(iter(self._cache))
            del self._cache[victim]

    def forget(self, client, catalog_id):
        doomed = [k for k in self._cache if k[0] == client and k[1] == catalog_id]
        for _slot in doomed:
            del self._cache[_slot]
        return len(doomed)
