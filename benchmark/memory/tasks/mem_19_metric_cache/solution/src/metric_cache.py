from collections import OrderedDict


class MetricCache:
    def __init__(self, ttl=60.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._items = OrderedDict()

    def _slot(self, project, feed_id, epoch):
        return (project, feed_id, epoch)

    def get(self, project, feed_id, epoch, now):
        _slot = self._slot(project, feed_id, epoch)
        item = self._items.get(_slot)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._items.move_to_end(_slot)
        return value

    def put(self, project, feed_id, epoch, value, now):
        _slot = self._slot(project, feed_id, epoch)
        self._items[_slot] = (value, now)
        self._items.move_to_end(_slot)
        self._trim(now)
        return value

    def _trim(self, now):
        if self.max_entries is None:
            return
        while len(self._items) > self.max_entries:
            victim = None
            for _slot, (_, stamp) in self._items.items():
                if now - stamp > self.ttl:
                    victim = _slot
                    break
            if victim is None:
                victim = next(iter(self._items))
            del self._items[victim]

    def purge(self, project, feed_id):
        doomed = [k for k in self._items if k[0] == project and k[1] == feed_id]
        for _slot in doomed:
            del self._items[_slot]
        return len(doomed)
