from collections import OrderedDict


class ThemeCache:
    def __init__(self, ttl=30.0, max_entries=None):
        self.ttl = ttl
        self.max_entries = max_entries
        self._entries = OrderedDict()

    def _slot(self, app, stage, build):
        return (app, stage, build)

    def get(self, app, stage, build, now):
        _slot = self._slot(app, stage, build)
        item = self._entries.get(_slot)
        if item is None:
            return None
        value, stamp = item
        if now - stamp > self.ttl:
            return None
        self._entries.move_to_end(_slot)
        return value

    def put(self, app, stage, build, value, now):
        _slot = self._slot(app, stage, build)
        self._entries[_slot] = (value, now)
        self._entries.move_to_end(_slot)
        if self.max_entries is not None:
            while len(self._entries) > self.max_entries:
                self._entries.popitem(last=False)
        return value

    def purge(self, app, stage):
        doomed = [k for k in self._entries if k[0] == app and k[1] == stage]
        for _slot in doomed:
            del self._entries[_slot]
        return len(doomed)
