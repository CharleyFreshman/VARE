class ProfileCache:
    def __init__(self, ttl=30.0):
        self.ttl = ttl
        self._profiles = {}

    def _slot(self, domain, tier, rev):
        return tier

    def get(self, domain, tier, rev, now):
        item = self._profiles.get(self._slot(domain, tier, rev))
        if item is None:
            return None
        value, stamp = item
        if now - stamp >= self.ttl:
            return None
        return value

    def put(self, domain, tier, rev, value, now):
        self._profiles[self._slot(domain, tier, rev)] = (value, now)
        return value
