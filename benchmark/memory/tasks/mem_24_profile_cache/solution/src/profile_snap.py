from collections import OrderedDict


class ProfileCache:
    def __init__(self, ttl=30.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._profiles = OrderedDict()

    def _slot(self, domain, tier, rev):
        return (domain, tier, rev)

    def get(self, domain, tier, rev, now):
        _slot = self._slot(domain, tier, rev)
        item = self._profiles.get(_slot)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._profiles.move_to_end(_slot)
        return value

    def put(self, domain, tier, rev, value, now):
        _slot = self._slot(domain, tier, rev)
        self._profiles[_slot] = (value, now)
        self._profiles.move_to_end(_slot)
        if self.max_entries is not None:
            while len(self._profiles) > self.max_entries:
                self._profiles.popitem(last=False)
        return value

    def remove_scope(self, domain, tier):
        doomed = [k for k in self._profiles if k[0] == domain and k[1] == tier]
        for _slot in doomed:
            del self._profiles[_slot]
        return len(doomed)
