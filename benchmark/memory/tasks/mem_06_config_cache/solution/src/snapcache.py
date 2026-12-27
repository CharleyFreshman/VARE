from collections import OrderedDict


class SnapshotCache:
    def __init__(self, ttl=30.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._store = OrderedDict()

    def key(self, namespace, env, revision):
        return (namespace, env, revision)

    def get(self, namespace, env, revision, now):
        key = self.key(namespace, env, revision)
        item = self._store.get(key)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._store.move_to_end(key)
        return value

    def put(self, namespace, env, revision, value, now):
        key = self.key(namespace, env, revision)
        self._store[key] = (value, now)
        self._store.move_to_end(key)
        if self.max_entries is not None:
            while len(self._store) > self.max_entries:
                self._store.popitem(last=False)
        return value

    def drop(self, namespace, env):
        doomed = [k for k in self._store if k[0] == namespace and k[1] == env]
        for key in doomed:
            del self._store[key]
        return len(doomed)
