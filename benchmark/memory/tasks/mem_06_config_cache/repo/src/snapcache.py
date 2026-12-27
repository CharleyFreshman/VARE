class SnapshotCache:
    def __init__(self, ttl=30.0):
        self.ttl = ttl
        self._store = {}

    def key(self, namespace, env, revision):
        return env

    def get(self, namespace, env, revision, now):
        item = self._store.get(self.key(namespace, env, revision))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, namespace, env, revision, value, now):
        self._store[self.key(namespace, env, revision)] = (value, now)
        return value
