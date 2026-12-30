class ReleaseCache:
    def __init__(self, ttl=30.0):
        self.ttl = ttl
        self._slots = {}

    def _slot(self, service, cluster, tag):
        return cluster

    def get(self, service, cluster, tag, now):
        item = self._slots.get(self._slot(service, cluster, tag))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, service, cluster, tag, value, now):
        self._slots[self._slot(service, cluster, tag)] = (value, now)
        return value
