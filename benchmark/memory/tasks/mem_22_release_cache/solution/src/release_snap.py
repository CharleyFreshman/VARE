from collections import OrderedDict


class ReleaseCache:
    def __init__(self, ttl=30.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._slots = OrderedDict()

    def _slot(self, service, cluster, tag):
        return (service, cluster, tag)

    def get(self, service, cluster, tag, now):
        _slot = self._slot(service, cluster, tag)
        item = self._slots.get(_slot)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._slots.move_to_end(_slot)
        return value

    def put(self, service, cluster, tag, value, now):
        _slot = self._slot(service, cluster, tag)
        self._slots[_slot] = (value, now)
        self._slots.move_to_end(_slot)
        if self.max_entries is not None:
            while len(self._slots) > self.max_entries:
                self._slots.popitem(last=False)
        return value

    def evict_scope(self, service, cluster):
        doomed = [k for k in self._slots if k[0] == service and k[1] == cluster]
        for _slot in doomed:
            del self._slots[_slot]
        return len(doomed)
